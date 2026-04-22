AI Engineering for Java

Amazon SDE II Interview Prep — Handwritten Notes (Digital)

Page 1 — AI Engineering for Java

1. LangChain

→ Framework → Orchestrator

2. Vector Database

→ Pinecone, Weaviate, ElasticSearch

→ Store data in Text → Embedding

→ Embedding Model | Embedding Store | Object

3. RAG — Retrieval Augmented Generation

→ Pipeline

→ Embed → Search → Store → Query → Prompt → LLM → Response

4. OpenAI Model (LLMs)

→ External API

→ OpenAI dependency

5. Relevant Data

→ Hybrid Search (keyword + context)

→ Increase K search doc

6. Reduce Hallucination

→ Strict Prompt

→ Response Validation Layer

→ Confidence Scoring

7. Tokenization

→ Cost | Limit | Each word = 1 token

8. Large Document

→ Convert into chunks

→ Store embedding for these chunks

→ Retrieve relevant chunks

9. Optimized Cost

→ Cache embeddings → Use smaller model

→ Cache Response

→ Reduce Prompt size / Limit tokens

→ Batch Processing

10. Scale System

→ Stateless microservice

→ Kafka: async

→ Horizontal Scaling

→ Vector DB Scaling

Page 2 — Behavioural Stories & Advanced Topics

*. Behavioural Story

→ Failure

→ Improve Performance

→ Implement Parallel Processing

11. How to Secure Data

→ Mask PII before sending to LLM

→ Use private deployment

→ Encrypt using REST

12. Why NOT Fine-Tune instead of RAG?

→ RAG → Real time data, no retraining needed

→ Fine-tune → Static knowledge, expensive to update

BEST RAG is preferred for dynamic, up-to-date knowledge

GOOD ANS Design a RAG-based system with a clear separation of Ingestion, Embedding, Retrieval & Generation layer. → Use chunking to manage token limit → Vector database for semantic search → Validation layer to reduce hallucination → For scale, introducing Kafka & caching → For enterprise, leaning on data governance & response accuracy

13. How Versioning?

→ Version Prompts

→ Version Models

→ A/B Testing

→ Rollback Capability

Page 3 — Monitoring, MCP, Agents & Advanced RAG

14. LLM Evaluation & Monitoring

→ Response Evaluation

→ Prompt Evaluation Framework

→ Logging & Tracing AI Responses

→ Metrics:

→ Hallucination Rate

→ Response Quality

→ Latency

Tools LangSmith (LangChain ecosystem)

15. AI Observability & Debugging

→ Prompt Logging

→ Input / Output Tracking

→ Token Usage Tracking

→ Failure Analysis

16. Model Context Protocol (MCP) — Tool Calling

→ Call API → Query DB → Trigger Workflow

17. Function Calling | AI Agent

→ Tool Calling

→ Multi-step CUE

→ Move from Chat → Action → Agent-based System

18. Advanced RAG

→ Hybrid Search

→ Metadata Filtering

→ Multi-vector Retrieval

→ Re-ranking Model

19. AI Security

→ PII Masking

→ Prompt Injection Attacks

→ Secure Prompt Design

→ Data Compliance

Page 4 — System Design: Tiny URL & Akka

*. System Design — Tiny URL

→ Short-URL

→ Long-URL

→ User

AKKA

1. Why Akka Better?

→ No shared mutable state

→ No locks

→ Built-in concurrency control

→ Natural distributed

→ Highly scalable

→ Fault isolation

2. Failure — Let it Fail Philosophy

→ How? Supervision Strategy:

→ Resume → Ignore failure, continue

→ Restart → Recreate actor

→ Stop → Eliminate actor

→ Escalate → Pass failure upward

3. Supervision Strategy — How parent acts when child fails

→ Types:

→ One-on-One

→ All-for-One

4. Scale → Akka Cluster

5. How to Reduce Hallucination?

See Refer to Topic #6 above — Strict Prompt, Response Validation Layer, Confidence Scoring

Amazon SDE II Interview Prep | AI Engineering for Java | Handwritten Notes — Digital

