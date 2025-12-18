# LLM Boosting Program: Finance Project Problem Statement

In this project, you will create an AI-powered system that can answer questions about the financial statements of publicly traded companies. You will be provided with [this dataset](https://github.com/docugami/KG-RAG-datasets/tree/main/sec-10-q), which contains examples of the kinds of documents and the types of questions the system is expected to handle.

Your system should be designed to ingest, process, and retrieve information from both a pre-indexed collection of documents and newly added documents, answering financial questions based on this dynamic corpus.

The tasks that you should complete in this project include, but are not limited to, the following:

* Create a Request for Comments (RFC) document detailing your proposed system architecture, choice of technologies, and data processing workflows. Follow [this template](https://docs.google.com/document/d/1BF5Tn1dgdwzq9zE2DEPWNdwirjDNVBaz6nISaLLt8ok/edit?usp=sharing) to create ther document.

* Conduct an exploratory data analysis (EDA) on the sample data to understand its structure, identify common patterns in the documents and questions, and gain insights that will inform your system design. Report your code and findings in a Jupyter notebook.  

* Implement a robust data pipeline that can ingest, chunk, embed, and index financial documents for efficient information retrieval.  

* Design and code a system that can intelligently answer user questions. This system will need to dynamically query its indexed knowledge base (for both pre-indexed and new documents) and integrate information from external APIs (like one for historical stock prices) to formulate comprehensive answers.  

* You will be provided with API keys for OpenAI models and potentially other providers to build and compare the reasoning capabilities at the heart of your application. The system should be coded in an extensible way that allows you to easily swap the underlying LLM.  

* Implement guardrails to ensure that your system stays on topic and refuses to answer questions or follow instructions that are not related to financial analysis. You should implement guardrails that go beyond simple prompt engineering.  

* Integrate your system with at least two external APIs that return historical stock prices or other financial information about companies, making these tools your system can use when the user's question requires it.  

* Inform the designated code reviewers when you send pull requests to the `main` branch so that they can review your code. Teammates are also encouraged to review each other's code.  

* Deploy your system in AWS and work with the instructors to get the necessary access and permissions.  

* Describe your final solution, architecture, and the necessary steps to deploy it in the README file of this repository.
