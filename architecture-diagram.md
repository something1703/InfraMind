# InfraMind: AWS Architecture Diagram

## High-Level Four-Plane Architecture

```mermaid
graph TB
    subgraph DATA["DATA PLANE (Sample Inference Workload)"]
        Lambda["AWS Lambda<br/>Inference Functions"]
        ECS["Amazon ECS<br/>Inference Tasks"]
        ALB["Application<br/>Load Balancer"]
        
        ALB --> Lambda
        ALB --> ECS
    end
    
    subgraph CONTROL["CONTROL PLANE (Autonomous Agent)"]
        SF["AWS Step Functions<br/>Agent Workflow"]
        ObsLambda["Lambda: Observation<br/>Engine"]
        ReasonLambda["Lambda: Reasoning<br/>Engine"]
        ExpLambda["Lambda: Experiment<br/>Designer/Executor"]
        ActionLambda["Lambda: Action<br/>Executor"]
        ExplainLambda["Lambda: Explanation<br/>Generator"]
        
        SF --> ObsLambda
        ObsLambda --> ReasonLambda
        ReasonLambda --> ExpLambda
        ExpLambda --> ActionLambda
        ActionLambda --> ExplainLambda
    end
    
    subgraph LEARNING["LEARNING PLANE (Operational Memory)"]
        OpenSearch["Amazon OpenSearch<br/>Serverless<br/>(Vector Store)"]
        DynamoDB["Amazon DynamoDB<br/>(Experience Metadata)"]
        S3["Amazon S3<br/>(Experiment Logs)"]
        
        OpenSearch -.->|RAG Retrieval| ReasonLambda
        ExplainLambda -->|Store Experience| OpenSearch
        ExplainLambda -->|Store Metadata| DynamoDB
        ExpLambda -->|Log Experiments| S3
    end
    
    subgraph GOVERNANCE["GOVERNANCE PLANE (Safety & Budget)"]
        SSM["AWS Systems Manager<br/>Parameter Store<br/>(Policies & Limits)"]
        CostExplorer["AWS Cost Explorer<br/>API<br/>(Real-time Cost)"]
        ServiceQuotas["AWS Service Quotas<br/>API<br/>(Capacity Limits)"]
        IAM["AWS IAM<br/>(Permission Boundaries)"]
        
        SSM -.->|Constraints| ObsLambda
        CostExplorer -.->|Cost Data| ObsLambda
        ServiceQuotas -.->|Quota Check| ObsLambda
        IAM -.->|Enforce Permissions| ActionLambda
    end
    
    subgraph EVENTING["EVENT & OBSERVABILITY"]
        CW["Amazon CloudWatch<br/>(Metrics & Alarms)"]
        EB["Amazon EventBridge<br/>(Event Routing)"]
        SQS["Amazon SQS<br/>(Decision Buffer)"]
        
        Lambda -->|Metrics| CW
        ECS -->|Metrics| CW
        CW -->|Alarms| EB
        EB -->|Trigger| SF
        EB -->|Schedule (15min)| SF
        SF -.->|Rate Limit| SQS
    end
    
    subgraph AI["AI SERVICES"]
        Bedrock["Amazon Bedrock<br/>Claude (Reasoning)<br/>Titan (Embeddings)"]
        
        ReasonLambda <-->|LLM Reasoning| Bedrock
        ExplainLambda <-->|Generate Explanation| Bedrock
        ExplainLambda <-->|Create Embeddings| Bedrock
    end
    
    ActionLambda -->|Modify Infrastructure| Lambda
    ActionLambda -->|Modify Infrastructure| ECS
    
    style DATA fill:#e1f5ff
    style CONTROL fill:#fff4e1
    style LEARNING fill:#e8f5e9
    style GOVERNANCE fill:#fce4ec
    style EVENTING fill:#f3e5f5
    style AI fill:#fff9c4
```

## Detailed Agent Workflow

```mermaid
sequenceDiagram
    participant CW as CloudWatch<br/>Alarms
    participant EB as EventBridge
    participant SF as Step Functions<br/>Agent Workflow
    participant Obs as Observation<br/>Engine
    participant Gov as Governance<br/>Validator
    participant RAG as OpenSearch<br/>(RAG)
    participant Reason as Reasoning<br/>Engine
    participant Bedrock as Amazon<br/>Bedrock
    participant Exp as Experiment<br/>Engine
    participant Action as Action<br/>Executor
    participant Explain as Explanation<br/>Generator
    participant Learn as Experience<br/>Writer
    participant Infra as Infrastructure<br/>(Lambda/ECS)
    
    CW->>EB: Alarm Triggered<br/>(Latency SLA Violation)
    EB->>SF: Start Execution
    SF->>Obs: Observe System State
    Obs->>CW: Fetch Metrics
    Obs->>SF: System State Snapshot
    
    SF->>Gov: Check Constraints
    Gov->>Gov: Validate Budget,<br/>SLA, Quotas
    
    alt Constraints Violated
        Gov->>SF: Reject (Log & Exit)
    else Constraints OK
        Gov->>SF: Proceed
        SF->>RAG: Retrieve Similar<br/>Experiences
        RAG->>SF: Top-5 Past Situations
        
        SF->>Reason: Reason About Actions
        Reason->>Bedrock: LLM Reasoning<br/>(Claude Haiku)
        Bedrock->>Reason: Recommended Action<br/>+ Confidence
        Reason->>SF: Decision + Confidence
        
        alt Low Confidence (<0.7)
            SF->>Exp: Design Experiment
            Exp->>Infra: Apply Treatment<br/>(10% traffic)
            Exp->>Exp: Monitor 10 min
            Exp->>Infra: Rollback to Baseline
            Exp->>SF: Experiment Results
        end
        
        SF->>Action: Execute Action
        Action->>Infra: Modify Configuration<br/>(Scale/Instance Type)
        Action->>Action: Monitor 5 min<br/>(Auto-rollback if SLA violated)
        Action->>SF: Execution Status
        
        SF->>Explain: Generate Explanation
        Explain->>Bedrock: Create Human-Readable<br/>Summary
        Explain->>SF: Structured Explanation
        
        SF->>Learn: Store Experience
        Learn->>Bedrock: Generate Embedding<br/>(Titan)
        Learn->>RAG: Index Experience
        Learn->>SF: Learning Complete
    end
```

## Cost & Event Flow

```mermaid
graph LR
    subgraph Metrics["Metric Sources"]
        M1["CloudWatch<br/>Metrics"]
        M2["Cost Explorer<br/>API"]
        M3["Service Quotas<br/>API"]
    end
    
    subgraph Triggers["Trigger Mechanisms"]
        T1["CloudWatch<br/>Alarms"]
        T2["EventBridge<br/>Schedule<br/>(15 min)"]
        T3["Manual<br/>Invocation"]
    end
    
    subgraph Agent["Agent Core"]
        SF["Step Functions<br/>Workflow"]
    end
    
    subgraph Actions["Infrastructure Actions"]
        A1["Scale Lambda<br/>Concurrency"]
        A2["Scale ECS<br/>Task Count"]
        A3["Change Instance<br/>Types"]
    end
    
    M1 --> T1
    M2 --> SF
    M3 --> SF
    
    T1 --> SF
    T2 --> SF
    T3 --> SF
    
    SF --> A1
    SF --> A2
    SF --> A3
    
    A1 -.->|Feedback| M1
    A2 -.->|Feedback| M1
    A3 -.->|Feedback| M1
    
    style Metrics fill:#e3f2fd
    style Triggers fill:#fff3e0
    style Agent fill:#f3e5f5
    style Actions fill:#e8f5e9
```

## Key Architecture Principles

1. **Four-Plane Separation**
   - Data Plane: Sample inference workload (Lambda/ECS)
   - Control Plane: Autonomous agent logic (Step Functions + Lambda)
   - Learning Plane: Operational memory (OpenSearch + DynamoDB + S3)
   - Governance Plane: Safety enforcement (IAM + SSM + Cost Explorer)

2. **Event-Driven Architecture**
   - CloudWatch Alarms trigger agent on SLA violations
   - EventBridge schedules periodic evaluations (every 15 minutes)
   - SQS provides rate limiting and decision buffering

3. **AI-Powered Reasoning**
   - Amazon Bedrock (Claude Haiku) for decision reasoning
   - Amazon Bedrock (Titan Embeddings) for vector embeddings
   - OpenSearch Serverless for RAG-based experience retrieval

4. **Safety Mechanisms**
   - IAM permission boundaries limit agent actions
   - SSM Parameter Store enforces budget and SLA constraints
   - Automatic rollback on SLA violations
   - Rate limiting (max 4 actions/hour)

5. **Cost Optimization**
   - Serverless-first (Lambda, Step Functions, OpenSearch Serverless)
   - On-demand pricing (DynamoDB, S3)
   - Claude Haiku (cost-efficient LLM)
   - Control plane <10% of total cost

---

**Diagram Format:** Mermaid (can be rendered in GitHub, GitLab, VS Code, or converted to PNG/SVG)

**Usage:**
- Copy Mermaid code blocks into any Mermaid-compatible renderer
- Use [Mermaid Live Editor](https://mermaid.live) for interactive editing
- Export to PNG/SVG for presentations

**Diagram Coverage:**
- ✅ Four-plane architecture
- ✅ All AWS services
- ✅ Event flow (CloudWatch → EventBridge → Step Functions)
- ✅ Decision flow (Observe → Reason → Experiment → Act → Explain → Learn)
- ✅ Learning feedback loop
- ✅ Safety and governance mechanisms
