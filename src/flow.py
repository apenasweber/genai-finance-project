from metaflow import FlowSpec, step, Parameter
from config.config import cfg
from src.file_reader import process_files
from loguru import logger
import chromadb
from langchain_text_splitters import RecursiveCharacterTextSplitter
from pathlib import Path

logger.add("logs/flow.log", rotation="10 MB", retention="1 days", level="INFO")

class DocumentProcessingFlow(FlowSpec):
    
    persist_dir = Parameter(name='persist_dir', default=str(cfg.persist_dir))
    collection_name = Parameter(name='collection_name', default=cfg.collection_name)

    def _get_collection(self):
        Path(self.persist_dir).mkdir(parents=True, exist_ok=True)
        client = chromadb.PersistentClient(path=self.persist_dir)
        return client.get_or_create_collection(
            name=self.collection_name,
            metadata={"hnsw:space": "cosine"}
        )

    @step
    def start(self):
        self.next(self.process_documents)

    @step
    def process_documents(self):
        docs_dict = process_files(cfg)
        self.docs = [(file_id, file_info) for file_id, file_info in docs_dict.items()]
        self.next(self.add_to_vector_store)

    @step
    def add_to_vector_store(self):
        collection = self._get_collection()
        
        splitter = RecursiveCharacterTextSplitter(
            chunk_size=cfg.chunk_size,
            chunk_overlap=cfg.chunk_overlap
        )
        
        for file_id, file_info in self.docs:
            content = file_info["processed_file_path"].read_text()
            chunks = splitter.split_text(content)
            
            chunk_ids = [f"{file_id}_chunk_{i}" for i in range(len(chunks))]
            chunk_metadatas = [
                {**file_info["metadata"], "chunk_index": i}
                for i in range(len(chunks))
            ]
            
            batch_size = 100
            for i in range(0, len(chunks), batch_size):
                collection.add(
                    ids=chunk_ids[i:i + batch_size],
                    documents=chunks[i:i + batch_size],
                    metadatas=chunk_metadatas[i:i + batch_size]
                )
        
        self.next(self.end)
    
    @step
    def end(self):
        collection = self._get_collection()
        logger.info(f"Collection count: {collection.count()}")
        pass

if __name__ == "__main__":
    flow = DocumentProcessingFlow()
    flow.run()