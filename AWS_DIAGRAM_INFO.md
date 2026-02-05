# AWS Architecture Diagram - InfraMind

## ✅ Generated Successfully! (Refined Version)

The AWS architecture diagram has been created: **`inframind_aws_architecture.png`**

## Recent Improvements

### ✅ Enhanced Features
1. **Clear EventBridge → Step Functions Arrow** - Bold blue arrow shows agent trigger flow
2. **Strengthened Governance Gating** - Orange dashed arrows show constraint enforcement at multiple points
3. **Renamed Data Plane Label** - Now clearly states "Prototype: Lambda/ECS Sample Workload"
4. **Clean Action/Rollback Arrows** - Red bold arrow with "modify infrastructure (with auto-rollback)" label

## What's in the Diagram

The diagram visualizes the complete InfraMind architecture with all AWS services:

### Data Plane (Prototype: Lambda/ECS Sample Workload)
- **Application Load Balancer** - Routes inference requests
- **Lambda Inference Functions** - Serverless inference
- **ECS Inference Tasks** - Container-based inference

### Control Plane (Autonomous Agent)
- **Step Functions** - Agent orchestration (triggered by EventBridge)
- **Lambda Functions**:
  - **Observation Engine** - Collects metrics
  - **Governance Validator** - Enforces constraints (NEW: explicit gating)
  - **Reasoning Engine** - LLM-based decision making
  - **Experiment Engine** - Controlled experiments
  - **Action Executor** - Infrastructure changes
  - **Explanation Generator** - Structured explanations

### AI Services
- **Amazon Bedrock** - Claude for reasoning, Titan for embeddings

### Learning Plane (Operational Memory)
- **OpenSearch Serverless** - Vector store for RAG
- **DynamoDB** - Experience metadata
- **S3** - Experiment logs and explanations

### Governance Plane (Safety & Budget Enforcement)
- **SSM Parameter Store** - Budget limits, SLA thresholds
- **IAM** - Permission boundaries
- **Cost Explorer API** - Real-time cost data
- **Service Quotas API** - Capacity limits

### Event & Observability
- **CloudWatch** - Metrics and alarms
- **EventBridge** - Event routing (clear trigger to Step Functions)

## Key Features Shown

1. **Event Flow**: CloudWatch → EventBridge → **Step Functions** (bold blue arrow)
2. **Governance Gating**: Multiple constraint checks (orange dashed arrows) before actions
3. **Decision Flow**: Observation → **Governance Check** → Reasoning → Experiment → Action → Explanation
4. **Learning Loop**: Experiences stored in OpenSearch, retrieved for future decisions
5. **Feedback Loop**: Actions modify infrastructure with auto-rollback (red bold arrow)
6. **Safety Constraints**: Governance plane enforces policies at multiple checkpoints

## Diagram Improvements

| Improvement | Before | After |
|-------------|--------|-------|
| **EventBridge Arrow** | Generic connection | Bold blue "trigger agent" arrow |
| **Governance** | Single SSM check | Multi-point validation (SSM + Cost + Quotas) |
| **Data Plane Label** | "Sample Workload" | "Prototype: Lambda/ECS Sample Workload" |
| **Action Arrows** | Simple "modify" | "modify infrastructure (with auto-rollback)" |

## How to Use

### For Presentations
- Open `inframind_aws_architecture.png` in any image viewer
- Insert into PowerPoint, Google Slides, or Keynote
- High-resolution PNG suitable for projection
- Professional AWS icons for credibility

### For Documentation
- Include in README or technical documentation
- Reference in hackathon submission materials
- Use in architecture review presentations

### For Editing
If you need to modify the diagram:
1. Edit `generate_aws_diagram_simple.py`
2. Run: `$env:Path += ";C:\Program Files\Graphviz\bin"; uvx --with diagrams --with graphviz python generate_aws_diagram_simple.py`
3. New diagram will be generated

## Alternative Formats

You also have **Mermaid diagrams** in `architecture-diagram.md`:
- Three comprehensive diagrams (high-level, sequence, flow)
- Can be rendered in GitHub, GitLab, VS Code
- Exportable to PNG/SVG via [Mermaid Live Editor](https://mermaid.live)

## Comparison

| Format | Pros | Cons |
|--------|------|------|
| **PNG (this file)** | Ready to use, professional AWS icons, high-res, clear governance flow | Static, requires Python to regenerate |
| **Mermaid** | Text-based, version-controllable, GitHub-native | Requires renderer, less polished icons |

**Recommendation**: Use the PNG for presentations and the Mermaid for documentation.

---

**Generated**: January 25, 2026  
**Tool**: Python diagrams library + Graphviz  
**Resolution**: High-resolution PNG  
**Version**: Refined with governance gating and clear flows  
**Status**: Ready for hackathon submission ✅
