# InfraMind: System Design Specification

An autonomous AI control-plane that learns how to run AI inference infrastructure efficiently, safely, and intelligently.

---

## Hackathon Scope & Demonstration Focus

**This design describes a hackathon-scale autonomous prototype:**

The architecture demonstrates four core capabilities:
1. **Autonomous agent lifecycle** (observe → reason → experiment → act → explain → learn)
2. **Experience-based learning** through retrieval-augmented generation (RAG)
3. **Controlled experimentation** with safety guarantees
4. **Explainable decision-making** with structured reasoning

**Prototype Implementation:**
- **Data Plane:** Simplified sample inference workload (Lambda or ECS-based, not production-scale)
- **Control Plane:** Full autonomous agent implementation
- **Learning Plane:** Operational memory with vector search (OpenSearch)
- **Governance Plane:** Budget and safety enforcement

**Architectural Generalization:**
While the prototype manages a sample workload, the architectural patterns apply to any AI inference infrastructure. The four-plane separation, learning mechanisms, and safety guarantees are designed to scale beyond this demonstration.

---

## 1. Design Philosophy

InfraMind is built on three foundational principles:

1. **Separation of Concerns:** Data plane (inference serving), control plane (decision-making), learning plane (experience storage), and governance plane (safety enforcement) are architecturally isolated.

2. **Experience Over Rules:** The system learns from operational history rather than executing predefined rules. Past situations inform future decisions through retrieval-augmented reasoning.

3. **Explainability as a First-Class Requirement:** Every action produces a structured explanation. Transparency is not optional—it is architecturally mandated.

---

## 2. High-Level Architecture

### 2.1 Four-Plane Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                        DATA PLANE                            │
│  (Sample Inference Workload for Demonstration)              │
│  Lambda Functions / ECS Tasks                                │
└─────────────────────────────────────────────────────────────┘
                              │
                              │ Metrics (CloudWatch)
                              ▼
┌─────────────────────────────────────────────────────────────┐
│                      CONTROL PLANE                           │
│  ┌──────────────┐    ┌──────────────┐    ┌──────────────┐  │
│  │  Observation │───▶│   Reasoning  │───▶│   Action     │  │
│  │    Engine    │    │    Engine    │    │   Executor   │  │
│  └──────────────┘    └──────────────┘    └──────────────┘  │
│         │                    │                    │          │
│         │                    ▼                    │          │
│         │            ┌──────────────┐             │          │
│         │            │ Experimentation│            │          │
│         │            │    Engine    │             │          │
│         │            └──────────────┘             │          │
└─────────┼────────────────────┼────────────────────┼─────────┘
          │                    │                    │
          ▼                    ▼                    ▼
┌─────────────────────────────────────────────────────────────┐
│                      LEARNING PLANE                          │
│  ┌──────────────────────────────────────────────────────┐   │
│  │  Operational Memory (OpenSearch Vector Store)        │   │
│  │  - Past experiences indexed by system state          │   │
│  │  - Outcome quality scores                            │   │
│  └──────────────────────────────────────────────────────┘   │
│  ┌──────────────────────────────────────────────────────┐   │
│  │  Experiment Archive (S3 + DynamoDB)                  │   │
│  └──────────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────────┘
                              │
                              │ Constraints
                              ▼
┌─────────────────────────────────────────────────────────────┐
│                    GOVERNANCE PLANE                          │
│  - Budget Enforcement (Cost Explorer API)                   │
│  - SLA Constraints (SSM Parameters)                         │
│  - Quota Limits (Service Quotas API)                        │
│  - IAM Permission Boundaries                                │
└─────────────────────────────────────────────────────────────┘
```


### 2.2 Plane Responsibilities

| Plane | Purpose | Key Components | AWS Services |
|-------|---------|----------------|--------------|
| **Data Plane** | Serve inference requests (sample workload) | Inference endpoints, load balancers | Lambda, ECS |
| **Control Plane** | Autonomous decision-making | Observation, reasoning, action execution | Step Functions, Lambda, Bedrock |
| **Learning Plane** | Store and retrieve operational knowledge | Experience memory, experiment logs | OpenSearch, DynamoDB, S3 |
| **Governance Plane** | Enforce safety and budget constraints | Policy validation, quota checks | IAM, SSM, Cost Explorer, Service Quotas |

---

## 3. Agent Lifecycle & Workflow

### 3.1 Autonomous Agent Loop

The system operates as a closed-loop autonomous agent with enhanced intelligence:

```
┌─────────────┐
│   OBSERVE   │  Collect metrics, detect state changes
└──────┬──────┘
       │
       ▼
┌─────────────┐
│  VALIDATE   │  Check governance constraints, Safe Mode status
└──────┬──────┘
       │
       ▼
┌─────────────┐
│   ANOMALY   │  Detect unusual patterns (NEW)
│  DETECTION  │
└──────┬──────┘
       │
       ▼
┌─────────────┐
│  FORECAST   │  Predict future load patterns (NEW)
└──────┬──────┘
       │
       ▼
┌─────────────┐
│   REASON    │  Retrieve experiences, evaluate alternatives
└──────┬──────┘
       │
       ▼
    ┌──────────────┐
    │ Confidence?  │
    └──┬───────┬───┘
       │       │
   Low │       │ High
       │       │
       ▼       ▼
┌─────────────┐  ┌─────────────┐
│ EXPERIMENT  │  │   DECIDE    │
└──────┬──────┘  └──────┬──────┘
       │                │
       └────────┬───────┘
                ▼
         ┌─────────────┐
         │     ACT     │  Execute (Safe Mode: suggest only, Live Mode: execute)
         └──────┬──────┘
                │
                ▼
         ┌─────────────┐
         │   EXPLAIN   │  Generate structured explanation with cost attribution
         └──────┬──────┘
                │
                ▼
         ┌─────────────┐
         │    LEARN    │  Store experience, update memory
         └─────────────┘
```

### 3.2 Trigger Mechanisms

The agent is invoked by:

1. **CloudWatch Alarms:** SLA violations, cost thresholds, anomaly detection
2. **Scheduled Events:** Periodic evaluation (e.g., every 15 minutes via EventBridge)
3. **Manual Invocation:** User-initiated review via API or console

### 3.3 State Machine Design (AWS Step Functions)

The agent workflow is implemented as a Step Functions state machine:

```json
{
  "Comment": "InfraMind Autonomous Agent Workflow",
  "StartAt": "ObserveSystemState",
  "States": {
    "ObserveSystemState": {
      "Type": "Task",
      "Resource": "arn:aws:lambda:...:function:ObservationEngine",
      "Next": "CheckGovernanceConstraints"
    },
    "CheckGovernanceConstraints": {
      "Type": "Task",
      "Resource": "arn:aws:lambda:...:function:GovernanceValidator",
      "Next": "EvaluateConstraints"
    },
    "EvaluateConstraints": {
      "Type": "Choice",
      "Choices": [
        {
          "Variable": "$.constraintsViolated",
          "BooleanEquals": true,
          "Next": "LogConstraintViolation"
        }
      ],
      "Default": "RetrieveSimilarExperiences"
    },
    "RetrieveSimilarExperiences": {
      "Type": "Task",
      "Resource": "arn:aws:lambda:...:function:ExperienceRetrieval",
      "Next": "ReasonAboutActions"
    },
    "ReasonAboutActions": {
      "Type": "Task",
      "Resource": "arn:aws:lambda:...:function:ReasoningEngine",
      "Next": "EvaluateConfidence"
    },
    "EvaluateConfidence": {
      "Type": "Choice",
      "Choices": [
        {
          "Variable": "$.confidence",
          "NumericLessThan": 0.7,
          "Next": "DesignExperiment"
        }
      ],
      "Default": "ExecuteAction"
    },
    "DesignExperiment": {
      "Type": "Task",
      "Resource": "arn:aws:lambda:...:function:ExperimentDesigner",
      "Next": "RunExperiment"
    },
    "RunExperiment": {
      "Type": "Task",
      "Resource": "arn:aws:lambda:...:function:ExperimentExecutor",
      "Next": "EvaluateExperimentOutcome"
    },
    "EvaluateExperimentOutcome": {
      "Type": "Task",
      "Resource": "arn:aws:lambda:...:function:ExperimentEvaluator",
      "Next": "ExecuteAction"
    },
    "ExecuteAction": {
      "Type": "Task",
      "Resource": "arn:aws:lambda:...:function:ActionExecutor",
      "Next": "GenerateExplanation"
    },
    "GenerateExplanation": {
      "Type": "Task",
      "Resource": "arn:aws:lambda:...:function:ExplanationGenerator",
      "Next": "StoreExperience"
    },
    "StoreExperience": {
      "Type": "Task",
      "Resource": "arn:aws:lambda:...:function:ExperienceWriter",
      "End": true
    },
    "LogConstraintViolation": {
      "Type": "Task",
      "Resource": "arn:aws:lambda:...:function:ViolationLogger",
      "End": true
    }
  }
}
```

---

## 4. Component Design

### 4.1 Observation Engine

**Purpose:** Collect and normalize operational signals from the data plane.

**Inputs:**
- CloudWatch metrics (latency, throughput, errors)
- Cost Explorer API (current spend)
- Service Quotas API (remaining capacity)
- DynamoDB (current infrastructure state)

**Outputs:**
- Normalized system state snapshot
- Detected anomalies or threshold violations
- Trigger reason (alarm, schedule, manual)

**Implementation:**
- Lambda function triggered by EventBridge
- Queries CloudWatch GetMetricStatistics API
- Fetches cost data from Cost Explorer (hourly granularity)
- Reads current configuration from DynamoDB state table

**Key Logic:**
```python
def observe_system_state(event):
    metrics = fetch_cloudwatch_metrics(['p95_latency', 'request_rate', 'error_rate'])
    cost = fetch_current_cost()
    config = fetch_infrastructure_config()
    quotas = fetch_service_quotas()
    
    state = {
        'timestamp': now(),
        'metrics': metrics,
        'cost': cost,
        'config': config,
        'quotas': quotas,
        'trigger': event['trigger_reason']
    }
    
    return state
```

### 4.2 Governance Validator

**Purpose:** Enforce budget, SLA, and quota constraints before reasoning begins.

**Inputs:**
- Current system state
- SSM parameters (budget limits, SLA thresholds, Safe Mode flag)
- Service Quotas API (hard limits)

**Outputs:**
- Constraint validation result (pass/fail)
- Available action space (what actions are permitted)
- Safe Mode status (suggest-only vs. execute)

**Implementation:**
- Lambda function (Node.js 22.x)
- Reads constraints from SSM Parameter Store
- Checks current spend against budget caps
- Validates SLA compliance
- Checks Safe Mode flag

**Key Constraints Checked:**
- Daily/weekly/monthly budget not exceeded
- Experiment budget allocation available
- SLA thresholds not violated
- Service quotas not exhausted
- Minimum stability period elapsed since last action
- Safe Mode enabled (default) or Live Mode (user-enabled)

**Safe Mode Logic:**
```javascript
async function checkSafeMode() {
    const safeModeParam = await ssm.getParameter({
        Name: '/inframind/config/safe_mode'
    }).promise();
    
    const safeMode = safeModeParam.Parameter.Value === 'true';
    
    return {
        safeMode: safeMode,
        executionAllowed: !safeMode,
        message: safeMode ? 
            'Safe Mode: Decision will be suggested, not executed' : 
            'Live Mode: Decision will be executed autonomously'
    };
}

### 4.3 Experience Retrieval (RAG)

**Purpose:** Find similar past situations to inform current decision.

**Inputs:**
- Current system state (metrics, config)
- Query context (time of day, workload type)

**Outputs:**
- Top-k similar experiences (k=5)
- Each experience includes: state, action, outcome, confidence

**Implementation:**
- Lambda function
- Amazon OpenSearch Serverless (vector engine)
- Embedding generation via Amazon Bedrock (Titan Embeddings)

**Retrieval Process:**
```python
def retrieve_similar_experiences(current_state):
    # Generate embedding for current state
    state_vector = bedrock_embed(current_state)
    
    # Query OpenSearch vector store
    query = {
        "size": 5,
        "query": {
            "knn": {
                "state_embedding": {
                    "vector": state_vector,
                    "k": 5
                }
            }
        },
        "filter": {
            "range": {
                "outcome_quality": {"gte": 0.5}  # Only retrieve successful experiences
            }
        }
    }
    
    results = opensearch_client.search(index="experiences", body=query)
    return results['hits']['hits']
```

**Experience Schema:**
```json
{
  "experience_id": "exp_20260125_143022",
  "timestamp": "2026-01-25T14:30:22Z",
  "state": {
    "p95_latency_ms": 245,
    "request_rate_rps": 150,
    "cost_per_hour": 12.50,
    "instance_count": 3,
    "instance_type": "ml.g4dn.xlarge"
  },
  "state_embedding": [0.123, -0.456, ...],
  "action": {
    "type": "scale_up",
    "parameters": {"target_count": 5}
  },
  "outcome": {
    "latency_delta_ms": -45,
    "cost_delta_per_hour": 8.33,
    "sla_met": true,
    "duration_minutes": 120
  },
  "confidence": 0.82,
  "regret_score": 0.15,
  "outcome_quality": 0.85
}
```

### 4.4 Reasoning Engine

**Purpose:** Evaluate action alternatives and select optimal decision using LLM-based reasoning.

**Inputs:**
- Current system state
- Retrieved similar experiences
- Available actions (from governance validator)
- Constraints and objectives

**Outputs:**
- Recommended action
- Confidence score
- Reasoning trace
- Alternatives considered

**Implementation:**
- Lambda function
- Amazon Bedrock (Claude 3.5 Sonnet or Haiku for cost efficiency)
- Structured prompt engineering

**Reasoning Prompt Template:**
```
You are an infrastructure optimization agent. Your goal is to maintain latency SLAs while minimizing cost.

CURRENT SITUATION:
- p95 latency: {p95_latency}ms (SLA: <200ms)
- Request rate: {request_rate} rps
- Current cost: ${cost_per_hour}/hour
- Infrastructure: {instance_count}x {instance_type}

SIMILAR PAST EXPERIENCES:
{retrieved_experiences}

AVAILABLE ACTIONS:
1. scale_up: Add instances (cost increase, latency decrease)
2. scale_down: Remove instances (cost decrease, latency risk)
3. change_instance_type: Switch to different instance (cost/latency trade-off)
4. no_action: Maintain current state

CONSTRAINTS:
- Budget remaining today: ${budget_remaining}
- Must maintain p95 < 200ms
- Cannot exceed {quota_limit} instances

Analyze the situation and recommend an action. Provide:
1. Recommended action with parameters
2. Confidence score (0-1)
3. Reasoning (why this action is optimal)
4. Trade-offs (cost vs latency impact)
5. Risks (what could go wrong)
6. Alternatives considered and why rejected

Output as JSON.
```

**Response Parsing:**
```python
def reason_about_actions(state, experiences, constraints):
    prompt = build_reasoning_prompt(state, experiences, constraints)
    
    response = bedrock_client.invoke_model(
        modelId='anthropic.claude-3-haiku-20240307-v1:0',
        body=json.dumps({
            "anthropic_version": "bedrock-2023-05-31",
            "messages": [{"role": "user", "content": prompt}],
            "max_tokens": 2000,
            "temperature": 0.3  # Lower temperature for more deterministic reasoning
        })
    )
    
    reasoning_output = json.loads(response['body'].read())
    return reasoning_output
```


### 4.5 Experiment Designer

**Purpose:** When confidence is low, design a controlled experiment to validate hypothesis.

**Inputs:**
- Proposed action (from reasoning engine)
- Current system state
- Experiment budget constraints

**Outputs:**
- Experiment specification
- Success criteria
- Rollback plan

**Implementation:**
- Lambda function
- Generates experiment configuration

**Experiment Design:**
```python
def design_experiment(proposed_action, state, constraints):
    experiment = {
        "experiment_id": generate_id(),
        "hypothesis": f"Action {proposed_action['type']} will improve latency without violating budget",
        "treatment": {
            "action": proposed_action,
            "traffic_percentage": 10,  # Affect only 10% of traffic
            "duration_minutes": 10
        },
        "control": {
            "current_config": state['config']
        },
        "success_criteria": {
            "latency_improvement": ">5%",
            "cost_increase": "<20%",
            "error_rate": "<1%"
        },
        "rollback_triggers": {
            "latency_degradation": ">10%",
            "error_rate_spike": ">2%",
            "cost_explosion": ">50%"
        },
        "budget_allocation": min(constraints['experiment_budget'], 5.0)  # Max $5 per experiment
    }
    return experiment
```

### 4.6 Experiment Executor

**Purpose:** Run controlled experiment with automatic rollback.

**Inputs:**
- Experiment specification
- Infrastructure APIs (Auto Scaling, ECS, Lambda)

**Outputs:**
- Experiment results (metrics before/after)
- Success/failure determination

**Implementation:**
- Lambda function with extended timeout (15 minutes)
- Step Functions wait state for experiment duration
- CloudWatch metric monitoring

**Execution Flow:**
```python
def run_experiment(experiment_spec):
    # 1. Snapshot current state
    baseline_metrics = capture_metrics(duration_seconds=60)
    
    # 2. Apply treatment to subset of traffic
    apply_configuration_change(
        action=experiment_spec['treatment']['action'],
        traffic_percentage=experiment_spec['treatment']['traffic_percentage']
    )
    
    # 3. Monitor for duration
    start_time = now()
    while elapsed_time() < experiment_spec['treatment']['duration_minutes']:
        current_metrics = capture_metrics(duration_seconds=30)
        
        # Check rollback triggers
        if should_rollback(current_metrics, experiment_spec['rollback_triggers']):
            rollback_configuration()
            return {
                "status": "rolled_back",
                "reason": "Rollback trigger activated",
                "metrics": current_metrics
            }
        
        sleep(30)
    
    # 4. Capture final metrics
    treatment_metrics = capture_metrics(duration_seconds=60)
    
    # 5. Rollback to baseline
    rollback_configuration()
    
    # 6. Evaluate success
    success = evaluate_success_criteria(
        baseline_metrics,
        treatment_metrics,
        experiment_spec['success_criteria']
    )
    
    return {
        "status": "completed",
        "success": success,
        "baseline": baseline_metrics,
        "treatment": treatment_metrics,
        "cost": calculate_experiment_cost(start_time, now())
    }
```

### 4.7 Action Executor

**Purpose:** Apply approved infrastructure changes to the data plane.

**Inputs:**
- Approved action (from reasoning or experiment)
- Target infrastructure (Auto Scaling Groups, ECS services, Lambda functions)

**Outputs:**
- Execution status
- Configuration change record

**Implementation:**
- Lambda function with IAM permissions for infrastructure modification
- Boto3 SDK for AWS API calls

**Supported Actions:**
```python
def execute_action(action, target_infrastructure):
    action_type = action['type']
    
    if action_type == 'scale_up':
        return scale_auto_scaling_group(
            asg_name=target_infrastructure['asg_name'],
            desired_capacity=action['parameters']['target_count']
        )
    
    elif action_type == 'scale_down':
        return scale_auto_scaling_group(
            asg_name=target_infrastructure['asg_name'],
            desired_capacity=action['parameters']['target_count']
        )
    
    elif action_type == 'change_instance_type':
        return update_launch_template(
            template_id=target_infrastructure['launch_template_id'],
            instance_type=action['parameters']['new_instance_type']
        )
    
    elif action_type == 'update_lambda_concurrency':
        return lambda_client.put_function_concurrency(
            FunctionName=target_infrastructure['function_name'],
            ReservedConcurrentExecutions=action['parameters']['concurrency']
        )
    
    elif action_type == 'no_action':
        return {"status": "no_change", "reason": "Explicit decision to maintain current state"}
    
    else:
        raise ValueError(f"Unknown action type: {action_type}")
```

**Safety Mechanisms:**
```python
def execute_action_with_safety(action, target_infrastructure):
    # 1. Dry-run validation
    validate_action(action, target_infrastructure)
    
    # 2. Check rate limits
    if action_rate_limit_exceeded():
        return {"status": "rate_limited", "retry_after": 300}
    
    # 3. Record pre-action state
    pre_action_state = snapshot_infrastructure_state()
    
    # 4. Execute action
    result = execute_action(action, target_infrastructure)
    
    # 5. Monitor for 5 minutes
    monitor_post_action_metrics(duration_seconds=300)
    
    # 6. Auto-rollback if SLA violated
    if sla_violated():
        rollback_to_state(pre_action_state)
        return {"status": "rolled_back", "reason": "SLA violation detected"}
    
    return result
```

### 4.8 Explanation Generator

**Purpose:** Produce human-readable, structured explanation for every action.

**Inputs:**
- Action taken
- Reasoning trace (from reasoning engine)
- Retrieved experiences
- Outcome metrics

**Outputs:**
- Structured explanation (JSON)
- Human-readable summary

**Implementation:**
- Lambda function
- Amazon Bedrock for natural language generation

**Explanation Structure:**
```json
{
  "explanation_id": "exp_20260125_143500",
  "timestamp": "2026-01-25T14:35:00Z",
  "action": {
    "type": "scale_up",
    "parameters": {"target_count": 5},
    "executed": true
  },
  "reasoning": {
    "primary_signal": "p95 latency exceeded 200ms SLA (observed: 245ms)",
    "supporting_signals": [
      "Request rate increased 30% in last hour",
      "CPU utilization at 85%"
    ],
    "similar_experiences": [
      {
        "experience_id": "exp_20260115_091200",
        "similarity_score": 0.89,
        "outcome": "Latency reduced by 45ms after scaling to 5 instances"
      }
    ]
  },
  "alternatives_considered": [
    {
      "action": "change_instance_type",
      "rejected_reason": "Higher cost ($15/hr increase) with uncertain latency benefit. Scaling is lower risk."
    },
    {
      "action": "no_action",
      "rejected_reason": "SLA violation would persist. Unacceptable given user-facing workload."
    }
  ],
  "trade_offs": {
    "cost_impact": "+$8.33/hour (66% increase)",
    "latency_impact": "Expected -40ms based on similar past situations",
    "risk_level": "low"
  },
  "risks": [
    "Over-provisioning if traffic drops suddenly",
    "Cost increase may exceed daily budget if sustained >8 hours"
  ],
  "confidence": 0.82,
  "human_summary": "Scaled from 3 to 5 instances because p95 latency (245ms) exceeded SLA (200ms). Similar situation on Jan 15 resolved successfully with same action. Cost will increase by $8/hr but latency should improve by ~40ms. Low risk of issues."
}
```

### 4.9 Experience Writer

**Purpose:** Store operational experience in learning plane for future retrieval.

**Inputs:**
- System state (before action)
- Action taken
- Outcome observed
- Explanation generated

**Outputs:**
- Experience record stored in OpenSearch
- Metadata stored in DynamoDB

**Implementation:**
- Lambda function
- OpenSearch indexing
- DynamoDB for queryable metadata

**Storage Process:**
```python
def store_experience(state, action, outcome, explanation):
    # 1. Calculate outcome quality score
    outcome_quality = calculate_outcome_quality(outcome)
    
    # 2. Generate state embedding
    state_embedding = bedrock_embed(state)
    
    # 3. Create experience record
    experience = {
        "experience_id": generate_id(),
        "timestamp": now(),
        "state": state,
        "state_embedding": state_embedding,
        "action": action,
        "outcome": outcome,
        "explanation": explanation,
        "confidence": explanation['confidence'],
        "outcome_quality": outcome_quality,
        "regret_score": 0.0  # Will be updated later if better action discovered
    }
    
    # 4. Index in OpenSearch
    opensearch_client.index(
        index="experiences",
        id=experience['experience_id'],
        body=experience
    )
    
    # 5. Store metadata in DynamoDB
    dynamodb_table.put_item(Item={
        "experience_id": experience['experience_id'],
        "timestamp": experience['timestamp'],
        "action_type": action['type'],
        "outcome_quality": outcome_quality,
        "cost_delta": outcome['cost_delta_per_hour']
    })
    
    return experience['experience_id']
```

**Outcome Quality Calculation:**
```python
def calculate_outcome_quality(outcome):
    """
    Score from 0 (worst) to 1 (best) based on:
    - SLA compliance
    - Cost efficiency
    - Stability (no rollbacks)
    """
    score = 0.0
    
    # SLA compliance (40% weight)
    if outcome['sla_met']:
        score += 0.4
    
    # Cost efficiency (30% weight)
    if outcome['cost_delta_per_hour'] < 0:  # Cost decreased
        score += 0.3
    elif outcome['cost_delta_per_hour'] < 5:  # Small cost increase
        score += 0.15
    
    # Stability (30% weight)
    if not outcome.get('rolled_back', False):
        score += 0.3
    
    return score
```

### 4.10 Anomaly Detection Engine (NEW)

**Purpose:** Detect unusual patterns in infrastructure metrics before they become problems.

**Inputs:**
- Current metrics (latency, load, cost, errors)
- Historical baseline metrics
- Time-series data from CloudWatch

**Outputs:**
- Anomaly flags (latency spike, cost anomaly, error rate increase)
- Severity score (0-1)
- Anomaly type classification

**Implementation:**
- Lambda function (Node.js 22.x)
- Statistical anomaly detection (z-score, moving averages)
- CloudWatch Anomaly Detection integration

**Detection Logic:**
```javascript
async function detectAnomalies(currentMetrics, historicalBaseline) {
    const anomalies = [];
    
    // Latency anomaly detection
    const latencyZScore = calculateZScore(
        currentMetrics.p95_latency,
        historicalBaseline.latency_mean,
        historicalBaseline.latency_stddev
    );
    
    if (Math.abs(latencyZScore) > 2.5) {
        anomalies.push({
            type: 'latency_spike',
            severity: Math.min(1.0, Math.abs(latencyZScore) / 5.0),
            current_value: currentMetrics.p95_latency,
            expected_range: [
                historicalBaseline.latency_mean - 2 * historicalBaseline.latency_stddev,
                historicalBaseline.latency_mean + 2 * historicalBaseline.latency_stddev
            ]
        });
    }
    
    // Cost anomaly detection
    const costIncrease = (currentMetrics.cost_per_hour - historicalBaseline.cost_mean) / historicalBaseline.cost_mean;
    if (costIncrease > 0.3) {  // 30% increase
        anomalies.push({
            type: 'cost_anomaly',
            severity: Math.min(1.0, costIncrease),
            current_value: currentMetrics.cost_per_hour,
            baseline: historicalBaseline.cost_mean
        });
    }
    
    // Error rate anomaly
    if (currentMetrics.error_rate > historicalBaseline.error_rate_p95) {
        anomalies.push({
            type: 'error_rate_spike',
            severity: currentMetrics.error_rate / historicalBaseline.error_rate_p95,
            current_value: currentMetrics.error_rate,
            baseline: historicalBaseline.error_rate_mean
        });
    }
    
    return {
        anomalies_detected: anomalies.length > 0,
        anomalies: anomalies,
        timestamp: new Date().toISOString()
    };
}
```

### 4.11 Predictive Forecasting Engine (NEW)

**Purpose:** Predict future load patterns to enable proactive scaling decisions.

**Inputs:**
- Historical load patterns (last 7-14 days)
- Time-of-day patterns
- Day-of-week patterns
- Current trend

**Outputs:**
- Load forecast for next 1-4 hours
- Confidence bands (upper/lower bounds)
- Trend direction (increasing, decreasing, stable)

**Implementation:**
- Lambda function (Node.js 22.x)
- Time-series forecasting (exponential smoothing, moving averages)
- Pattern recognition for daily/weekly cycles

**Forecasting Logic:**
```javascript
async function forecastLoad(historicalData, currentMetrics) {
    // Simple exponential smoothing with seasonal adjustment
    const hourOfDay = new Date().getHours();
    const dayOfWeek = new Date().getDay();
    
    // Get historical pattern for this time
    const historicalPattern = getHistoricalPattern(historicalData, hourOfDay, dayOfWeek);
    
    // Calculate trend
    const recentTrend = calculateTrend(historicalData.slice(-12));  // Last 3 hours
    
    // Forecast next 4 hours
    const forecast = [];
    for (let i = 1; i <= 4; i++) {
        const futureHour = (hourOfDay + i) % 24;
        const seasonalFactor = historicalPattern[futureHour] / historicalPattern[hourOfDay];
        
        const predictedLoad = currentMetrics.request_rate * seasonalFactor * (1 + recentTrend * i);
        const confidence = calculateConfidence(historicalData, futureHour);
        
        forecast.push({
            hour_offset: i,
            predicted_load: predictedLoad,
            confidence: confidence,
            upper_bound: predictedLoad * (1 + 0.2 / confidence),
            lower_bound: predictedLoad * (1 - 0.2 / confidence)
        });
    }
    
    return {
        forecast: forecast,
        trend: recentTrend > 0.05 ? 'increasing' : (recentTrend < -0.05 ? 'decreasing' : 'stable'),
        confidence: forecast[0].confidence
    };
}
```

### 4.12 Cost Attribution Engine (NEW)

**Purpose:** Track cost impact per decision and per inference for detailed cost intelligence.

**Inputs:**
- Action taken
- Pre-action cost rate
- Post-action cost rate
- Inference volume

**Outputs:**
- Cost delta per decision
- Cost per inference
- Cost attribution breakdown

**Implementation:**
- Lambda function (Node.js 22.x)
- Cost Explorer API integration
- DynamoDB for cost tracking

**Attribution Logic:**
```javascript
async function attributeCost(action, preActionState, postActionState) {
    const costDelta = postActionState.cost_per_hour - preActionState.cost_per_hour;
    const inferenceVolume = postActionState.request_rate * 3600;  // requests per hour
    
    const costPerInference = postActionState.cost_per_hour / inferenceVolume;
    
    // Store attribution
    await dynamodb.putItem({
        TableName: 'cost_attribution',
        Item: {
            action_id: action.action_id,
            timestamp: new Date().toISOString(),
            action_type: action.type,
            cost_delta_per_hour: costDelta,
            cost_per_inference: costPerInference,
            inference_volume: inferenceVolume,
            efficiency_score: calculateEfficiencyScore(costPerInference, postActionState.p95_latency)
        }
    }).promise();
    
    return {
        cost_delta_per_hour: costDelta,
        cost_per_inference: costPerInference,
        cost_efficiency_change: ((preActionState.cost_per_hour / preActionState.request_rate) - costPerInference) / (preActionState.cost_per_hour / preActionState.request_rate)
    };
}
```

---

## 5. Data Flow & Event Flow

### 5.1 Metric Collection Flow

```
CloudWatch Metrics ──┐
                     │
Cost Explorer API ───┼──▶ EventBridge Rule ──▶ Step Functions ──▶ Observation Engine
                     │         (every 15min)
Service Quotas API ──┘
```

### 5.2 Decision Flow

```
Observation Engine
    │
    ▼
Governance Validator ──▶ [Constraints OK?] ──No──▶ Log & Exit
    │                           │
    │                          Yes
    ▼                           │
Experience Retrieval            │
    │                           │
    ▼                           │
Reasoning Engine ◀──────────────┘
    │
    ▼
[Confidence > 0.7?] ──No──▶ Experiment Designer ──▶ Experiment Executor
    │                                                      │
   Yes                                                     │
    │                                                      │
    └──────────────────────────────────────────────────────┘
                            │
                            ▼
                    Action Executor
                            │
                            ▼
                  Explanation Generator
                            │
                            ▼
                    Experience Writer
```

### 5.3 Experiment Flow

```
Experiment Designer
    │
    ▼
Snapshot Baseline Metrics
    │
    ▼
Apply Treatment (10% traffic)
    │
    ▼
Monitor for 10 minutes ──▶ [Rollback Trigger?] ──Yes──▶ Immediate Rollback
    │                              │
    │                              No
    ▼                              │
Capture Treatment Metrics          │
    │                              │
    ▼                              │
Rollback to Baseline ◀─────────────┘
    │
    ▼
Evaluate Success Criteria
    │
    ▼
Return Results to Reasoning Engine
```

---

## 6. AWS Service Responsibilities

### 6.1 Service Mapping

| AWS Service | Role | Specific Usage |
|-------------|------|----------------|
| **AWS Step Functions** | Agent orchestration | State machine for agent lifecycle, workflow coordination |
| **AWS Lambda** | Execution runtime | All agent components (observation, reasoning, action, etc.) - Node.js 22.x |
| **Amazon Bedrock** | LLM reasoning | Claude 4.5 Sonnet for decision reasoning, Titan for embeddings |
| **Amazon OpenSearch Serverless** | Operational memory | Vector store for experience retrieval (RAG) |
| **Amazon DynamoDB** | State management | Current infrastructure state, experience metadata |
| **Amazon S3** | Artifact storage | Experiment logs, explanation archives, audit trail, dashboard hosting |
| **Amazon EventBridge** | Event routing | Scheduled triggers, alarm routing, event-driven invocation |
| **Amazon SQS** | Decision buffering | Queue for action requests, rate limiting, stability |
| **Amazon CloudWatch** | Observability | Metrics collection, alarms, agent performance monitoring |
| **AWS Cost Explorer API** | Cost awareness | Real-time cost data for decision-making and attribution |
| **AWS Service Quotas API** | Quota enforcement | Check remaining capacity before scaling |
| **AWS Systems Manager (SSM)** | Configuration | Store budget limits, SLA thresholds, Safe Mode flag, policies |
| **AWS IAM** | Security | Permission boundaries, least privilege access, demo resource restrictions |
| **AWS KMS** | Encryption | Data-at-rest encryption for S3, DynamoDB, OpenSearch |
| **AWS CDK** | Infrastructure as Code | Deployment automation, reproducible infrastructure |
| **API Gateway** | API layer | REST APIs for dashboard and external integrations |
| **Amazon CloudFront** | Content delivery | Dashboard CDN, HTTPS, global distribution |

**Total AWS Services: 17**


### 6.2 Data Storage Design

#### DynamoDB Tables

**Table: infrastructure_state**
- Purpose: Track current infrastructure configuration
- Partition Key: `resource_id` (e.g., "asg-inference-prod")
- Attributes: `instance_count`, `instance_type`, `last_modified`, `config_version`

**Table: experience_metadata**
- Purpose: Queryable index of experiences (complement to OpenSearch)
- Partition Key: `experience_id`
- Sort Key: `timestamp`
- GSI: `action_type-outcome_quality-index` for filtering by action type and quality
- Attributes: `action_type`, `outcome_quality`, `cost_delta`, `latency_delta`

**Table: action_history**
- Purpose: Audit trail of all actions taken
- Partition Key: `action_id`
- Sort Key: `timestamp`
- Attributes: `action_type`, `parameters`, `execution_status`, `explanation_id`

#### OpenSearch Index

**Index: experiences**
- Purpose: Vector similarity search for experience retrieval
- Mapping:
```json
{
  "mappings": {
    "properties": {
      "experience_id": {"type": "keyword"},
      "timestamp": {"type": "date"},
      "state": {"type": "object"},
      "state_embedding": {
        "type": "knn_vector",
        "dimension": 1536,
        "method": {
          "name": "hnsw",
          "engine": "nmslib"
        }
      },
      "action": {"type": "object"},
      "outcome": {"type": "object"},
      "confidence": {"type": "float"},
      "outcome_quality": {"type": "float"}
    }
  }
}
```

#### S3 Buckets

**Bucket: inframind-experiments**
- Purpose: Store detailed experiment logs
- Structure: `experiments/{year}/{month}/{day}/{experiment_id}.json`
- Lifecycle: Archive to Glacier after 90 days

**Bucket: inframind-explanations**
- Purpose: Store explanation artifacts
- Structure: `explanations/{year}/{month}/{day}/{explanation_id}.json`
- Lifecycle: Retain for 1 year

**Bucket: inframind-audit**
- Purpose: Audit trail for hackathon demonstration
- Structure: `audit/{year}/{month}/{day}/{action_id}.json`
- Lifecycle: Retain for demonstration period (90 days)

---

## 7. Learning & Experimentation Design

### 7.1 Experience-Based Learning (Not Training)

InfraMind does NOT train neural networks. Instead, it learns through **experience accumulation and retrieval**:

**Learning Mechanism:**
1. **Store:** Every action creates an experience record (state, action, outcome)
2. **Index:** Experiences are embedded and indexed in vector store
3. **Retrieve:** When facing new situation, retrieve similar past experiences
4. **Prefer:** Choose actions that worked well in similar situations
5. **Update:** Adjust outcome quality scores as more data accumulates

**Why This Approach:**
- No training infrastructure required (cost-efficient)
- Explainable (can show which past experience influenced decision)
- Incremental (improves continuously without retraining)
- Fast (retrieval is milliseconds, training would be hours)
- Robust (no catastrophic forgetting, no overfitting)

### 7.2 Regret Calculation

Over time, the system calculates "regret" for past decisions:

```python
def calculate_regret(experience_id):
    """
    Regret = How much better could we have done with a different action?
    """
    experience = fetch_experience(experience_id)
    
    # Find alternative actions taken in similar situations
    similar_situations = find_similar_states(experience['state'])
    
    # Compare outcomes
    best_alternative_outcome = max([s['outcome_quality'] for s in similar_situations])
    actual_outcome = experience['outcome_quality']
    
    regret = max(0, best_alternative_outcome - actual_outcome)
    
    # Update experience record
    update_experience_regret(experience_id, regret)
    
    return regret
```

High-regret experiences are down-weighted in future retrievals.

### 7.3 Experimentation Framework

**When to Experiment:**
- Decision confidence < 0.7
- No similar past experiences found
- Conflicting signals (e.g., cost rising but latency acceptable)
- New infrastructure configuration never tried before

**Experiment Design Principles:**
1. **Small Blast Radius:** Affect only 10% of traffic
2. **Time-Boxed:** Maximum 10 minutes duration
3. **Reversible:** Automatic rollback to baseline
4. **Budget-Limited:** Maximum $5 per experiment
5. **Safe:** Rollback triggers for latency, errors, cost

**Experiment Types:**

| Type | Purpose | Example |
|------|---------|---------|
| **A/B Test** | Compare two configurations | Instance type A vs B |
| **Ramp Test** | Gradual capacity increase | Scale from 3→4→5 instances |
| **Canary** | Validate new configuration | Deploy to 10% before full rollout |

### 7.4 Confidence Scoring

Confidence is calculated based on:

```python
def calculate_confidence(state, retrieved_experiences, reasoning_output):
    confidence = 0.0
    
    # Factor 1: Number of similar experiences (30% weight)
    num_experiences = len(retrieved_experiences)
    if num_experiences >= 5:
        confidence += 0.3
    elif num_experiences >= 3:
        confidence += 0.2
    elif num_experiences >= 1:
        confidence += 0.1
    
    # Factor 2: Similarity of experiences (30% weight)
    avg_similarity = mean([exp['similarity_score'] for exp in retrieved_experiences])
    confidence += 0.3 * avg_similarity
    
    # Factor 3: Outcome quality of past experiences (20% weight)
    avg_outcome_quality = mean([exp['outcome_quality'] for exp in retrieved_experiences])
    confidence += 0.2 * avg_outcome_quality
    
    # Factor 4: LLM reasoning certainty (20% weight)
    llm_certainty = reasoning_output.get('certainty', 0.5)
    confidence += 0.2 * llm_certainty
    
    return min(1.0, confidence)
```

---

## 8. Explainability Design

### 8.1 Explanation Requirements

Every action MUST produce:
1. **What:** Action taken and parameters
2. **Why:** Primary reasoning and supporting signals
3. **Alternatives:** Other options considered and why rejected
4. **Trade-offs:** Cost vs latency vs risk analysis
5. **Evidence:** Similar past experiences that informed decision
6. **Risks:** Potential negative outcomes
7. **Confidence:** How certain the system is

### 8.2 Explanation Storage & Access

**Storage:**
- Structured JSON in S3 (machine-readable)
- Indexed in DynamoDB for querying
- Linked to action execution records

**Access Methods:**
- API endpoint: `GET /explanations/{action_id}`
- CloudWatch Logs Insights queries
- Dashboard visualization

### 8.3 Explanation Quality Metrics

Track explanation usefulness:
- Human feedback (thumbs up/down)
- Explanation length (too verbose = bad)
- Reasoning coherence (LLM-evaluated)
- Prediction accuracy (did outcome match explanation?)

---

## 9. Budget-Aware Operation

### 9.1 Cost Tracking

**Real-Time Cost Awareness:**
```python
def get_current_cost_rate():
    """
    Fetch current hourly cost rate from Cost Explorer API
    """
    response = ce_client.get_cost_and_usage(
        TimePeriod={
            'Start': (now() - timedelta(hours=1)).strftime('%Y-%m-%d'),
            'End': now().strftime('%Y-%m-%d')
        },
        Granularity='HOURLY',
        Metrics=['UnblendedCost'],
        Filter={
            'Tags': {
                'Key': 'Project',
                'Values': ['InfraMind']
            }
        }
    )
    
    hourly_cost = float(response['ResultsByTime'][0]['Total']['UnblendedCost']['Amount'])
    return hourly_cost
```

### 9.2 Budget Enforcement

**Constraint Checking:**
```python
def check_budget_constraints(proposed_action):
    # Fetch budget limits from SSM
    daily_budget = float(ssm_client.get_parameter(Name='/inframind/budget/daily')['Parameter']['Value'])
    experiment_budget = float(ssm_client.get_parameter(Name='/inframind/budget/experiment')['Parameter']['Value'])
    
    # Calculate current spend
    current_daily_spend = get_daily_spend()
    current_experiment_spend = get_experiment_spend_today()
    
    # Estimate action cost impact
    estimated_cost_increase = estimate_action_cost(proposed_action)
    
    # Check constraints
    if current_daily_spend + estimated_cost_increase > daily_budget:
        return {
            "allowed": False,
            "reason": f"Would exceed daily budget (${daily_budget})"
        }
    
    if proposed_action['type'] == 'experiment':
        if current_experiment_spend + estimated_cost_increase > experiment_budget:
            return {
                "allowed": False,
                "reason": f"Would exceed experiment budget (${experiment_budget})"
            }
    
    return {"allowed": True}
```

### 9.3 Cost-Aware Decision Making

The reasoning engine explicitly considers cost in trade-off analysis:

```
Decision Matrix:
┌─────────────────┬──────────────┬──────────────┬──────────────┐
│ Action          │ Latency Δ    │ Cost Δ       │ Score        │
├─────────────────┼──────────────┼──────────────┼──────────────┤
│ Scale up (3→5)  │ -40ms (good) │ +$8/hr (bad) │ 0.65         │
│ Scale up (3→4)  │ -25ms (ok)   │ +$4/hr (ok)  │ 0.75 ← Best  │
│ Change instance │ -15ms (ok)   │ +$12/hr (bad)│ 0.45         │
│ No action       │ 0ms (bad)    │ $0 (good)    │ 0.30         │
└─────────────────┴──────────────┴──────────────┴──────────────┘
```

---

## 10. Safety & Governance

### 10.1 Safety Mechanisms

**1. Permission Boundaries (IAM)**
```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Effect": "Allow",
      "Action": [
        "autoscaling:SetDesiredCapacity",
        "autoscaling:UpdateAutoScalingGroup"
      ],
      "Resource": "arn:aws:autoscaling:*:*:autoScalingGroup:*:autoScalingGroupName/inframind-*",
      "Condition": {
        "NumericLessThanEquals": {
          "autoscaling:DesiredCapacity": 10
        }
      }
    }
  ]
}
```

**2. Rate Limiting**
- Maximum 4 actions per hour
- Minimum 15 minutes between actions (stability period)
- Implemented via DynamoDB conditional writes

**3. Automatic Rollback**
```python
def monitor_post_action(action_id, duration_seconds=300):
    """
    Monitor metrics for 5 minutes after action.
    Rollback if SLA violated.
    """
    start_time = now()
    pre_action_state = fetch_pre_action_state(action_id)
    
    while elapsed_time(start_time) < duration_seconds:
        current_metrics = fetch_current_metrics()
        
        if current_metrics['p95_latency'] > SLA_THRESHOLD:
            logger.warning(f"SLA violation detected after action {action_id}")
            rollback_to_state(pre_action_state)
            record_rollback(action_id, reason="SLA violation")
            return {"status": "rolled_back"}
        
        sleep(30)
    
    return {"status": "stable"}
```

**4. Quota Enforcement**
```python
def check_service_quotas(proposed_action):
    """
    Verify action won't exceed AWS service quotas
    """
    if proposed_action['type'] == 'scale_up':
        target_count = proposed_action['parameters']['target_count']
        
        # Check EC2 instance quota
        quota = sq_client.get_service_quota(
            ServiceCode='ec2',
            QuotaCode='L-1216C47A'  # Running On-Demand instances
        )
        
        current_usage = get_current_instance_count()
        
        if current_usage + target_count > quota['Quota']['Value']:
            return {
                "allowed": False,
                "reason": f"Would exceed EC2 instance quota ({quota['Quota']['Value']})"
            }
    
    return {"allowed": True}
```

### 10.2 Governance Policies (SSM Parameters)

**Parameter Store Structure:**
```
/inframind/
├── budget/
│   ├── daily          → "50.0"
│   ├── weekly         → "250.0"
│   └── experiment     → "10.0"
├── sla/
│   ├── p95_latency_ms → "200"
│   ├── p99_latency_ms → "500"
│   └── error_rate_pct → "1.0"
├── limits/
│   ├── max_instances  → "10"
│   ├── max_actions_per_hour → "4"
│   └── min_stability_minutes → "15"
└── config/
    ├── safe_mode      → "true"  (NEW: default to Safe Mode)
    ├── confidence_threshold → "0.7"
    ├── experiment_traffic_pct → "10"
    └── experiment_duration_min → "10"
```

**Safe Mode Configuration:**
- `safe_mode: true` (default) - Agent suggests decisions but does not execute
- `safe_mode: false` (Live Mode) - Agent executes decisions autonomously
- User must explicitly enable Live Mode via SSM parameter update

### 10.3 Audit Trail

**Comprehensive Logging:**
- Every action logged to S3 with versioning enabled
- CloudWatch Logs for real-time monitoring
- DynamoDB for queryable audit history

**Audit Record Schema:**
```json
{
  "audit_id": "aud_20260125_143500",
  "timestamp": "2026-01-25T14:35:00Z",
  "action_id": "act_20260125_143500",
  "action_type": "scale_up",
  "triggered_by": "cloudwatch_alarm",
  "decision_confidence": 0.82,
  "constraints_checked": {
    "budget": "passed",
    "sla": "passed",
    "quotas": "passed",
    "rate_limit": "passed"
  },
  "execution_status": "success",
  "rollback_occurred": false,
  "explanation_id": "exp_20260125_143500",
  "cost_impact": 8.33,
  "latency_impact": -42
}
```

---

## 11. Deployment Strategy

### 11.1 Infrastructure as Code (AWS CDK)

**Project Structure:**
```
inframind-cdk/
├── bin/
│   └── inframind.ts              # CDK app entry point
├── lib/
│   ├── control-plane-stack.ts   # Agent infrastructure
│   ├── learning-plane-stack.ts  # OpenSearch, DynamoDB
│   ├── governance-stack.ts      # IAM, SSM, budgets
│   └── data-plane-stack.ts      # Sample inference workload
├── lambda/
│   ├── observation/
│   ├── reasoning/
│   ├── experimentation/
│   ├── action/
│   └── learning/
└── stepfunctions/
    └── agent-workflow.asl.json
```

### 11.2 Deployment Phases

**Phase 1: Foundation (Day 1)**
- Deploy governance plane (IAM, SSM parameters)
- Deploy learning plane (OpenSearch, DynamoDB, S3)
- Deploy observation engine
- Validate metric collection

**Phase 2: Control Plane (Day 2)**
- Deploy reasoning engine with Bedrock integration
- Deploy action executor
- Deploy Step Functions workflow
- Test with dry-run mode

**Phase 3: Learning & Experimentation (Day 3)**
- Deploy experience retrieval (RAG)
- Deploy experiment framework
- Enable autonomous operation
- Monitor for 24 hours

**Phase 4: Optimization (Day 4)**
- Tune confidence thresholds
- Optimize Bedrock prompts
- Refine cost estimates
- Generate demo scenarios

### 11.3 CDK Stack Example

```typescript
export class ControlPlaneStack extends cdk.Stack {
  constructor(scope: Construct, id: string, props?: cdk.StackProps) {
    super(scope, id, props);

    // Observation Engine Lambda
    const observationFn = new lambda.Function(this, 'ObservationEngine', {
      runtime: lambda.Runtime.PYTHON_3_11,
      handler: 'index.handler',
      code: lambda.Code.fromAsset('lambda/observation'),
      timeout: cdk.Duration.seconds(30),
      environment: {
        STATE_TABLE: stateTable.tableName,
        METRICS_NAMESPACE: 'InfraMind'
      }
    });

    // Reasoning Engine Lambda
    const reasoningFn = new lambda.Function(this, 'ReasoningEngine', {
      runtime: lambda.Runtime.PYTHON_3_11,
      handler: 'index.handler',
      code: lambda.Code.fromAsset('lambda/reasoning'),
      timeout: cdk.Duration.seconds(60),
      environment: {
        BEDROCK_MODEL_ID: 'anthropic.claude-3-haiku-20240307-v1:0',
        OPENSEARCH_ENDPOINT: opensearchDomain.domainEndpoint
      }
    });

    // Step Functions State Machine
    const agentWorkflow = new sfn.StateMachine(this, 'AgentWorkflow', {
      definition: sfn.DefinitionBody.fromFile('stepfunctions/agent-workflow.asl.json'),
      timeout: cdk.Duration.minutes(15)
    });

    // EventBridge Rule (every 15 minutes)
    new events.Rule(this, 'ScheduledEvaluation', {
      schedule: events.Schedule.rate(cdk.Duration.minutes(15)),
      targets: [new targets.SfnStateMachine(agentWorkflow)]
    });

    // CloudWatch Alarm → EventBridge → Step Functions
    const latencyAlarm = new cloudwatch.Alarm(this, 'LatencyAlarm', {
      metric: new cloudwatch.Metric({
        namespace: 'AWS/Lambda',
        metricName: 'Duration',
        statistic: 'p95'
      }),
      threshold: 200,
      evaluationPeriods: 2
    });

    latencyAlarm.addAlarmAction(new cw_actions.SnsAction(alarmTopic));
  }
}
```

### 11.4 Bootstrap Process

**Initial Setup:**
```bash
# 1. Deploy infrastructure
cd inframind-cdk
npm install
cdk bootstrap
cdk deploy --all

# 2. Initialize SSM parameters
aws ssm put-parameter --name /inframind/budget/daily --value "50.0" --type String
aws ssm put-parameter --name /inframind/sla/p95_latency_ms --value "200" --type String

# 3. Create OpenSearch index
python scripts/create_opensearch_index.py

# 4. Deploy sample inference workload (data plane)
cdk deploy DataPlaneStack

# 5. Enable agent (start with dry-run mode)
aws ssm put-parameter --name /inframind/config/dry_run --value "true" --type String

# 6. Trigger first evaluation
aws stepfunctions start-execution \
  --state-machine-arn arn:aws:states:us-east-1:123456789012:stateMachine:AgentWorkflow \
  --input '{"trigger": "manual", "reason": "initial_bootstrap"}'
```

---

## 12. Monitoring & Observability

### 12.1 Agent Health Metrics

**CloudWatch Metrics Published:**
- `InfraMind/DecisionLatency` - Time to complete reasoning cycle
- `InfraMind/ConfidenceScore` - Average confidence of decisions
- `InfraMind/ExperimentCount` - Number of experiments run
- `InfraMind/ActionSuccessRate` - Percentage of actions that didn't rollback
- `InfraMind/BudgetUtilization` - Percentage of daily budget used
- `InfraMind/ExperienceCount` - Total experiences stored

### 12.2 Dashboard

**CloudWatch Dashboard Widgets:**
1. Agent decision timeline (actions taken over time)
2. Confidence trend (improving over time?)
3. Cost vs latency scatter plot
4. Experiment outcomes (success/failure)
5. Budget utilization gauge
6. SLA compliance percentage

### 12.3 Alarms

**Critical Alarms:**
- Agent execution failures (>2 in 1 hour)
- Budget exceeded (>90% of daily limit)
- SLA violations caused by agent (>1 in 24 hours)
- Experiment rollback rate (>50%)

---

## 13. Cost Estimation

### 13.1 Control Plane Cost Breakdown (Order of Magnitude)

| Service | Usage | Estimated Cost |
|---------|-------|----------------|
| **Step Functions** | ~3K executions/month | <$1 |
| **Lambda** | 10 functions, moderate invocations | ~$2-3 |
| **Bedrock (Claude Haiku)** | ~3K reasoning calls | ~$8-10 |
| **Bedrock (Titan Embeddings)** | ~100 embeddings/day | <$1 |
| **OpenSearch Serverless** | 1 OCU | ~$45 |
| **DynamoDB** | On-demand, light usage | ~$1-2 |
| **S3** | <20 GB storage | <$1 |
| **CloudWatch** | Metrics, logs, alarms | ~$5 |
| **Other Services** | EventBridge, Cost Explorer API | <$1 |
| **TOTAL (Monthly)** | | **~$60-70** |

**Hackathon Budget (48-72 hours):**
- Control plane: ~$5
- Data plane (sample workload): ~$15-25
- Experimentation budget: ~$10
- Buffer: ~$10
- **Total: ~$40-50** (well under $250 limit)

**Key Cost Principles:**
1. **Control plane is intentionally lightweight** (<10% of total spend)
2. **Budget awareness is a design principle**, not just a constraint
3. **Serverless-first architecture** minimizes idle costs
4. **Order-of-magnitude reasoning** guides decisions, not penny-perfect accounting

### 13.2 Cost Optimization Strategies

1. **Use Claude Haiku** (not Sonnet) for reasoning - significantly cheaper
2. **Cache Bedrock responses** for similar states
3. **Limit experiment frequency** (max 3 concurrent)
4. **Use OpenSearch Serverless** (pay only for usage)
5. **DynamoDB on-demand** (no wasted provisioned capacity)
6. **S3 lifecycle policies** for experiment logs

---

## 14. Limitations & Future Work

### 14.1 Current Limitations

- **Single Region:** No multi-region orchestration
- **Single Workload:** Optimized for one inference service at a time
- **Limited Action Space:** Only scaling and instance type changes
- **No Model Training:** Cannot optimize model architecture
- **Cold Start:** First 24-48 hours have low confidence due to no historical data

### 14.2 Future Enhancements

- **Multi-Objective Optimization:** Pareto frontier for cost/latency/carbon trade-offs
- **Predictive Scaling:** Anticipate load changes before they occur
- **Cross-Service Learning:** Share experiences across multiple inference services
- **Advanced Experimentation:** Multi-armed bandit algorithms, Bayesian optimization
- **Human-in-the-Loop:** Optional approval workflow for high-risk actions
- **Cost Attribution:** Per-customer or per-model cost tracking

---

## 15. Success Metrics

### 15.1 Technical Metrics

- [ ] Agent demonstrates stable operation over 48 hours
- [ ] Average decision latency <30 seconds
- [ ] RAG retrieval latency <2 seconds
- [ ] At least 10 autonomous decisions made
- [ ] At least 2 experiments executed successfully
- [ ] Zero budget violations
- [ ] Zero SLA violations caused by agent

### 15.2 Learning Metrics

- [ ] Decision confidence increases over time (trend line positive)
- [ ] Regret scores decrease over time
- [ ] At least 50 experiences stored
- [ ] At least 3 decisions influenced by retrieved experiences

### 15.3 Business Metrics

- [ ] Measurable cost reduction compared to static baseline
- [ ] SLA compliance maintained throughout demonstration
- [ ] System reaches optimal configuration within reasonable timeframe

---

## 16. Conclusion

InfraMind represents a fundamentally new approach to infrastructure management: **autonomous, experience-driven, explainable, and cost-aware**.

Unlike traditional autoscaling (reactive, rule-based) or managed services (opaque, one-size-fits-all), InfraMind:
- **Learns** from operational history
- **Experiments** when uncertain
- **Explains** every decision
- **Optimizes** for multiple objectives simultaneously
- **Operates** within strict safety and budget constraints

The system is built entirely on AWS-native services, requires no custom ML training, and can operate autonomously within a $250 hackathon budget.

**Key Innovation:** Treating infrastructure management as a sequential decision-making problem solved through experience retrieval (RAG) rather than explicit programming or black-box training.

---

