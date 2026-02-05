"""
Generate AWS Architecture Diagram for InfraMind - HORIZONTAL VERSION
Optimized for wide-screen presentations and slides
"""

from diagrams import Diagram, Cluster, Edge
from diagrams.aws.compute import Lambda, ECS
from diagrams.aws.integration import Eventbridge, SQS, StepFunctions
from diagrams.aws.ml import Sagemaker  # Using as proxy for Bedrock
from diagrams.aws.database import Dynamodb, Elasticache
from diagrams.aws.storage import S3
from diagrams.aws.management import Cloudwatch, SystemsManager
from diagrams.aws.security import IAM, KMS
from diagrams.aws.network import ELB

# Configure diagram for horizontal layout
graph_attr = {
    "fontsize": "14",
    "bgcolor": "white",
    "pad": "0.5",
    "splines": "ortho",
    "rankdir": "LR",  # Left to Right
    "nodesep": "1.0",
    "ranksep": "1.5"
}

with Diagram("InfraMind - Autonomous AI Control Plane (Horizontal)", 
             filename="inframind_aws_architecture_horizontal",
             direction="LR",  # Left to Right
             graph_attr=graph_attr,
             show=False):
    
    # Left side: Data Plane & Observability
    with Cluster("Data Plane\n(Prototype: Lambda/ECS\nSample Workload)"):
        alb = ELB("Application\nLoad Balancer")
        data_lambda = Lambda("Lambda\nInference")
        data_ecs = ECS("ECS\nInference")
        
        alb >> [data_lambda, data_ecs]
    
    cloudwatch = Cloudwatch("CloudWatch\nMetrics\n& Alarms")
    eventbridge = Eventbridge("EventBridge\nEvent Router")
    
    data_lambda >> Edge(label="metrics") >> cloudwatch
    data_ecs >> Edge(label="metrics") >> cloudwatch
    cloudwatch >> Edge(label="alarm triggers") >> eventbridge
    
    # Center: Control Plane
    with Cluster("Control Plane (Autonomous Agent)"):
        step_functions = StepFunctions("Step Functions\nOrchestration")
        
        with Cluster("Agent Workflow"):
            obs = Lambda("Observation")
            gov_check = Lambda("Governance\nValidator")
            reason = Lambda("Reasoning")
            experiment = Lambda("Experiment")
            action = Lambda("Action")
            explain = Lambda("Explanation")
            
            # Clear EventBridge → Step Functions arrow
            eventbridge >> Edge(label="trigger", color="blue", style="bold") >> step_functions
            
            # Workflow
            step_functions >> obs >> gov_check >> reason >> experiment >> action >> explain
    
    # Top: Governance Plane
    with Cluster("Governance Plane\n(Safety & Budget Enforcement)"):
        ssm = SystemsManager("SSM\nParameter Store\nBudget & SLA")
        cost_api = Lambda("Cost Explorer\nAPI")
        quota_api = Lambda("Service Quotas\nAPI")
        iam = IAM("IAM\nPermissions")
        
        # Governance gating - strengthened
        ssm >> Edge(label="constraints", style="dashed", color="orange") >> gov_check
        cost_api >> Edge(label="cost data", style="dashed", color="orange") >> gov_check
        quota_api >> Edge(label="quotas", style="dashed", color="orange") >> gov_check
        iam >> Edge(label="enforce", style="dashed", color="orange") >> action
    
    # Bottom: Learning Plane
    with Cluster("Learning Plane\n(Operational Memory)"):
        opensearch = Elasticache("OpenSearch\nServerless\nVector Store")
        dynamodb = Dynamodb("DynamoDB\nMetadata")
        s3 = S3("S3\nExperiment\nLogs")
        
        opensearch >> Edge(label="RAG", style="dashed") >> reason
        explain >> Edge(label="store") >> opensearch
        explain >> Edge(label="store") >> dynamodb
        experiment >> Edge(label="log") >> s3
    
    # AI Services
    bedrock = Sagemaker("Amazon Bedrock\nClaude + Titan")
    reason >> Edge(label="LLM") >> bedrock
    explain >> bedrock
    
    # Clean action/rollback arrows
    action >> Edge(label="modify infrastructure\n(with auto-rollback)", color="red", style="bold") >> [data_lambda, data_ecs]

print("✅ Horizontal AWS Architecture diagram generated: inframind_aws_architecture_horizontal.png")
