import os
import json
import asyncio
from typing import Optional

from bson import ObjectId
from loguru import logger
from pymongo import MongoClient
from pymongo.collection import Collection
from fastapi import FastAPI, HTTPException, Query
from fastapi.responses import StreamingResponse
from pydantic import BaseModel
from fastapi.middleware.cors import CORSMiddleware

from src.agent import get_agent
from src.guardrails import FinancialGuardrails, create_guardrails
from src.evaluation import ResponseEvaluator, create_evaluator

logger.add("logs/api.log", rotation="10 MB", retention="10 days", level="INFO")

app = FastAPI(
    title="Finance LLM API",
    description="AI-powered financial analysis assistant",
    version="1.0.0"
)

origins = [
    "http://localhost:3000",
    "http://127.0.0.1:3000",
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class MessageRequest(BaseModel):
    new_message: str
    conversation_id: Optional[str] = None


class StreamMessageRequest(BaseModel):
    message: str
    conversation_id: Optional[str] = None


class Message(BaseModel):
    role: str
    content: str


class ConversationMessagesResponse(BaseModel):
    conversation_id: str
    messages: list[Message]
    total_messages: int
    offset: int
    limit: int


guardrails: FinancialGuardrails = create_guardrails()
evaluator: ResponseEvaluator = create_evaluator()

_mongo_client: Optional[MongoClient] = None
_mongodb_available: Optional[bool] = None


def _check_mongodb_available() -> bool:
    """Check if MongoDB is available."""
    global _mongodb_available
    if _mongodb_available is not None:
        return _mongodb_available
    try:
        mongodb_uri = os.getenv('MONGODB_URI', 'mongodb://localhost:27017/')
        client = MongoClient(mongodb_uri, serverSelectionTimeoutMS=2000)
        client.admin.command('ping')
        _mongodb_available = True
        logger.info("MongoDB connection established")
    except Exception:
        _mongodb_available = False
        logger.warning("MongoDB not available, running in stateless mode")
    return _mongodb_available


def _get_mongodb_collection() -> Optional[Collection]:
    """Get MongoDB collection with connection pooling (singleton pattern)."""
    global _mongo_client
    if not _check_mongodb_available():
        return None
    if _mongo_client is None:
        mongodb_uri = os.getenv('MONGODB_URI', 'mongodb://localhost:27017/')
        _mongo_client = MongoClient(mongodb_uri, maxPoolSize=10)
    return _mongo_client["capstone"]["conversations"]


@app.post("/process_message")
def process_message(request: MessageRequest):
    """
    Processes a user message, maintains conversation history, and returns the agent's response.
    Includes guardrails validation and response evaluation.
    Works in stateless mode if MongoDB is not available.
    """
    input_validation = guardrails.validate_input(request.new_message)
    if not input_validation.is_valid:
        logger.warning(f"Input blocked: {input_validation.blocked_reason}")
        return {
            "messages": [{"role": "assistant", "content": input_validation.message}],
            "conversation_id": request.conversation_id,
            "blocked": True,
            "blocked_reason": input_validation.blocked_reason
        }
    
    collection = _get_mongodb_collection()
    messages = []
    conversation_id = request.conversation_id

    if collection and conversation_id:
        try:
            conv_id = ObjectId(conversation_id)
            conversation = collection.find_one({"_id": conv_id}, projection={"messages": {"$slice": -20}})
            if conversation:
                messages = conversation.get("messages", [])
        except Exception as e:
            logger.error(f"Error finding conversation: {e}")
            conversation_id = None

    initial_len = len(messages)
    messages.append({"role": "user", "content": request.new_message})

    agent = get_agent()
    result = agent.invoke({"messages": messages})
    
    new_messages = [msg.dict() for msg in result["messages"][initial_len+1:]]
    
    if new_messages:
        last_response = new_messages[-1].get("content", "")
        output_validation = guardrails.validate_output(last_response)
        if not output_validation.is_valid:
            logger.warning(f"Output blocked: {output_validation.blocked_reason}")
            new_messages[-1]["content"] = "I apologize, but I cannot provide that response. Please ask another question about financial analysis."
        
        evaluation = evaluator.calculate_metrics(
            query=request.new_message,
            response=last_response
        )
        logger.info(f"Response evaluation: overall={evaluation.overall_score}")
    
    if collection:
        if not conversation_id:
            insert_result = collection.insert_one({"messages": new_messages})
            conversation_id = str(insert_result.inserted_id)
        else:
            collection.update_one({"_id": ObjectId(conversation_id)}, {"$push": {"messages": {"$each": new_messages}}})
    
    return {"messages": new_messages, "conversation_id": conversation_id}


@app.post("/stream_message")
async def stream_message(request: StreamMessageRequest):
    """
    Stream a response using Server-Sent Events (SSE).
    Provides real-time token streaming for better UX.
    """
    input_validation = guardrails.validate_input(request.message)
    if not input_validation.is_valid:
        async def error_stream():
            yield f"data: {json.dumps({'type': 'error', 'content': input_validation.message})}\n\n"
            yield "data: [DONE]\n\n"
        return StreamingResponse(error_stream(), media_type="text/event-stream")
    
    async def generate():
        try:
            agent = get_agent()
            messages = [{"role": "user", "content": request.message}]
            
            yield f"data: {json.dumps({'type': 'start', 'conversation_id': request.conversation_id})}\n\n"
            
            result = agent.invoke({"messages": messages})
            response_content = result["messages"][-1].content
            
            words = response_content.split()
            for i, word in enumerate(words):
                chunk = word + (" " if i < len(words) - 1 else "")
                yield f"data: {json.dumps({'type': 'token', 'content': chunk})}\n\n"
                await asyncio.sleep(0.02)
            
            yield f"data: {json.dumps({'type': 'end', 'full_response': response_content})}\n\n"
            yield "data: [DONE]\n\n"
            
        except Exception as e:
            logger.error(f"Streaming error: {e}")
            yield f"data: {json.dumps({'type': 'error', 'content': str(e)})}\n\n"
            yield "data: [DONE]\n\n"
    
    return StreamingResponse(generate(), media_type="text/event-stream")


@app.get("/conversations")
def get_conversations():
    """Returns the last message of each of the last (up to 20) conversations."""
    collection = _get_mongodb_collection()
    if not collection:
        return {"message": "MongoDB not available, running in stateless mode", "conversations": []}
    
    conversations = collection.find().sort("_id", -1).limit(20)
    last_messages = []
    for conv in conversations:
        if conv.get("messages"):
            msg = conv.get("messages")[-1]
            msg["conversation_id"] = str(conv["_id"])
            last_messages.append(msg)

    return last_messages


@app.get("/conversations/{conversation_id}")
def get_conversation_messages(
    conversation_id: str,
    limit: int = Query(default=50, ge=1, le=100),
    offset: int = Query(default=0, ge=0)
):
    """Returns messages for a specific conversation with pagination."""
    collection = _get_mongodb_collection()
    if not collection:
        raise HTTPException(status_code=503, detail="MongoDB not available, running in stateless mode")

    try:
        conv_id = ObjectId(conversation_id)
    except Exception as e:
        logger.error(f"Invalid conversation ID format: {e}")
        raise HTTPException(status_code=400, detail="Invalid conversation ID format")

    conversation = collection.find_one({"_id": conv_id})

    if not conversation:
        raise HTTPException(status_code=404, detail="Conversation not found")

    messages = conversation.get("messages", [])
    total_messages = len(messages)

    reversed_messages = list(reversed(messages))
    paginated_messages = reversed_messages[offset:offset + limit]
    paginated_messages = list(reversed(paginated_messages))

    return {
        "conversation_id": conversation_id,
        "messages": paginated_messages,
        "total_messages": total_messages,
        "offset": offset,
        "limit": limit
    }


@app.get("/health")
def health_check():
    """Health check endpoint for monitoring."""
    return {
        "status": "healthy",
        "guardrails_enabled": True,
        "mongodb_available": _check_mongodb_available(),
        "version": "1.0.0"
    }


@app.get("/")
def read_root():
    return {"status": "online", "service": "Finance LLM API"}
