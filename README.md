

https://github.com/user-attachments/assets/02c2dd51-517e-41f4-aa7d-ca69fb08ee43

![Project Banner](images/Project_Banner.png)

# Retrieval-Augmented Generation (RAG) Pipeline & Enterprise e-Learning App

Generative AI has revolutionized various industries by enabling intelligent, context-aware solutions. This project is structured into two core parts:
1. **Retrieval-Augmented Generation (RAG) Pipeline**: Building a scalable backend that combines document retrieval with Large Language Models (LLMs) on AWS to deliver accurate, grounded answers from custom training documents.
2. **Enterprise e-Learning App to use RAG**: A practical AWS serverless application demonstrating the end-to-end **Workflow of the RAG app** for enterprise learners.

---

## Part 1: Retrieval-Augmented Generation (RAG) Pipeline

![RAG Pipeline](images/RAG_Pipleline.png)

The RAG pipeline provides a scalable system that retrieves relevant context from a vector knowledge base and combines it with a Large Language Model (LLM) to answer user questions. Based on the **RAG Pipeline** architecture diagram:

### Ingestion Pipeline
1. **Data Source & Data Type**: The **L&D Team** uploads training documents (PDFs) to **Amazon S3**:
   - `AmazonBedrock_UserGuide.pdf`
   - `Enterprise_AI_Guidance.pdf`
   - `gen-ai-inference-architecture-and-best-practices-on-aws.pdf`
2. **Data Chunking Strategy**: Uses **default chunking** to transform and split source PDFs into manageable **data chunks**.
3. **Embedding Model**: Uses **Amazon Nova Multimodal Embeddings** to convert the data chunks into dense vector embeddings.
4. **Vector Database (Similarity Search)**: Stores and indexes the embeddings for fast semantic similarity search.

### Query & Generation Pipeline
5. **User Question & Context Retrieval**: When a user asks a question (e.g., *"Question – Which Bedrock Model..."*), the question is converted into an embedding via the **Text Embedding Model** and queried against the **Vector Database** to retrieve relevant **Context Chunks**.
6. **Augmented Prompt & Large Language Model (LLM)**: The original **Question** and retrieved **Context** are combined (`Question + Context`) and passed to the **Large Language Model** to generate a grounded **Answer**, which is returned to the user.

### Architecture Considerations
- **RAG Evaluation**: **Bedrock Model Eval.** for evaluating retrieval and generation quality.
- **Monitoring & Observability**: **Amazon CloudWatch** for logging, metrics, and operational visibility.

---

## Part 2: Enterprise e-Learning App to use RAG

The **Enterprise e-Learning App** puts the RAG pipeline into action on **AWS Cloud**, enabling users (such as AWS Engineers) to query **Bedrock Knowledge Bases** using a serverless API workflow.

### Workflow of RAG App

![Workflow of RAG App](images/Workflow_of_RAG_app.png)

Based on the **Workflow of RAG app** architecture diagram on **AWS Cloud**, the request flows through the following components:

1. **AWS Engineer (E-Learning App User)**
   - The user submits a natural-language question as a prompt from the E-Learning App.
   - **Example Prompt**: `prompt = "What is Amazon Bedrock ?"`
2. **AWS API Gateway**
   - Receives the incoming prompt request from the E-Learning App user and routes it to the backend compute layer.
3. **AWS Lambda**
   - Receives the payload via `event['prompt']`.
   - Acts as the orchestration layer that invokes Amazon Bedrock using the Boto3 SDK.
4. **Bedrock Knowledge Bases**
   - **AWS Lambda** calls the **Agentic Retrieve Stream Boto3 API** to query **Bedrock Knowledge Bases**.
   - Retrieves relevant enterprise knowledge and streams back the grounded response to the user through the API pipeline.

### Setup Instructions

#### Environment & Dependencies

##### 1. AWS Bedrock Configuration
1. **Sign in to the AWS Console** and navigate to **Amazon Bedrock** in your target AWS Region.
2. **Enable Model Access**: Request and enable access to the required foundation models (**Amazon Nova Multimodal Embeddings** and the Large Language Model).
3. **Prepare Training Data in S3**: Upload your enterprise training PDF documents to an **Amazon S3** bucket:
   - `AmazonBedrock_UserGuide.pdf`
   - `Enterprise_AI_Guidance.pdf`
   - `gen-ai-inference-architecture-and-best-practices-on-aws.pdf`
4. **Create a Bedrock Knowledge Base**:
   - Choose **Managed Knowledge Base**.
   - Point the Knowledge Base data source to your S3 bucket.
   - Configure the chunking strategy (**default chunking**) and select **Amazon Nova Multimodal Embeddings**.
   - Choose **Managed vector store** to index your embeddings.
   - Run a **Sync** to ingest, chunk, embed, and index the documents.
5. **Copy the Knowledge Base ID** for use in your Lambda function.

##### 2. API Creation

###### 1. Lambda Function

```python
#1 Import json and boto3
import json
import boto3
#2 Create client connection to Bedrock Service - Boto3 API agentic_retrieve_stream https://docs.aws.amazon.com/boto3/latest/reference/services/bedrock-agent-runtime/client/agentic_retrieve_stream.html?utm_source=chatgpt.com
client = boto3.client('bedrock-agent-runtime')

def lambda_handler(event, context):
#3 Read and store question: {"prompt": "..."}
    query = event.get('prompt')
    print(query)

    #4 Query KB and receive streaming response
    response = client.agentic_retrieve_stream(
        agenticRetrieveConfiguration={
            "foundationModelConfiguration": {
                "bedrockFoundationModelConfiguration": {
                    "modelConfiguration": {"modelArn": f"arn:aws:bedrock:us-east-1:1967150xxxxx:inference-profile/us.amazon.nova-pro-v1:0"}
                },
                "type": "BEDROCK_FOUNDATION_MODEL",
            },
            "foundationModelType": "CUSTOM",
        },
        generateResponse=True,  # generate an answer, not just retrieve
        messages=[{"role": "user", "content": {"text": query}}],
        retrievers=[
            {"configuration": {"knowledgeBase": {"knowledgeBaseId": "LR5SFCPN3F"}}}
        ],
    )
    print(f"Raw data retrieved from KB: {response}")

    #5 Get final result
    for chunk in response["stream"]:
        print(f"Answer is chunk: {chunk}")

        if "result" in chunk:

            result = chunk["result"]

            # Complete generated answer
            answer = result["generatedResponse"]["answer"]
            print(f"Answer is: {answer}")

            # Citations
            citations = result["generatedResponse"].get(
                "citations", []
            )
            print(f"Citations are: {citations}")

            # Retrieved sources
            results = result.get("results", [])
            print(f"Results are: {results}")

#6 Return response
    return {
        "statusCode": 200,

        "body": json.dumps({
            "answer": answer,
            "citations": citations,
            "results": results
        }, default=str)
    }
```

1. **Create an AWS Lambda Function**:
   - Choose a Python runtime (e.g., Python 3.12).
   - Attach an **IAM Execution Role** with permissions to invoke Amazon Bedrock Knowledge Bases (`bedrock:Retrieve`, `bedrock:RetrieveAndGenerate`, etc.) and write logs to **Amazon CloudWatch**.
2. **Implement the Handler**:
   - Parse the incoming user prompt from `event.get('prompt')`.
   - Use **Boto3** (`boto3.client('bedrock-agent-runtime')`) to invoke `agentic_retrieve_stream` against your **Bedrock Knowledge Base ID**.
   - Return the generated response in the HTTP response body.

###### 2. Gateway
1. **Create an AWS API Gateway** (REST API or HTTP API).
2. **Create a Resource & Method** (e.g., `/elearning` with `POST`).
3. **Integrate with Lambda**: Configure the method to integrate with your `e-Learning` Lambda function.
4. **Enable CORS** (if calling from a web-based E-Learning App frontend).
5. **Deploy the API**: Deploy to a stage (e.g., `prod` or `dev`) and note the **Invoke URL**.

#### Testing and Debugging

##### 1. Streamlit UI
![Streamlit UI](images/StreamlitUi.png)

1. **Launch the Streamlit App**: Connects the **Tech Cloud Byte** E-Learning web interface to the deployed **API Gateway** endpoint.
2. **Ask Questions**: Users submit natural-language questions (e.g., *"Which models are approved in our organization ?"*) and receive grounded answers retrieved from the internal knowledge base.

##### 2. Monitoring & Logs
- Check **Amazon CloudWatch Logs** for the Lambda function to inspect incoming `event['prompt']` payloads, retrieved chunk events, final answers, latency, and any permission or timeout errors.
- Use **Bedrock Model Eval.** to evaluate RAG response accuracy and relevance.

**CloudWatch Logs — Chunk Output:**

![CloudWatch Logs Chunk](images/CloudWatchLogs_chunk.png)

**CloudWatch Logs — Final Answer:**

![CloudWatch Logs Answer](images/CloudWatchLogs_answer.png)

---

## Key Features
- **Grounded Responses**: Reduces hallucinations by anchoring LLM outputs in retrieved source documents from **Bedrock Knowledge Bases**.
- **Serverless AWS Workflow**: Uses **AWS API Gateway**, **AWS Lambda**, and **Bedrock Knowledge Bases** for scalable, low-maintenance deployment.
- **Modular Ingestion Pipeline**: L&D Team uploads PDFs to S3 → default chunking → **Amazon Nova Multimodal Embeddings** → vector database indexing.
- **Enterprise e-Learning Ready**: Designed specifically for AWS Engineers and E-Learning App users via the **Streamlit UI** (`Tech Cloud Byte`).
- **Observability & Evaluation**: Built-in architecture considerations for **Bedrock Model Eval.** and **Amazon CloudWatch**.

## Conclusion
This project demonstrates both how to build a Retrieval-Augmented Generation (RAG) pipeline on AWS and how to apply it in an **Enterprise e-Learning App**. By connecting **Amazon S3**, **Bedrock Knowledge Bases**, **AWS Lambda**, **AWS API Gateway**, and a **Streamlit UI**, users can query enterprise training materials efficiently and accurately.

## Contributing
Contributions are welcome! Please fork this repository and submit a pull request for any enhancements or bug fixes.

## Video Demo
<ADD_VIDEO_DEMO_URL_HERE>
