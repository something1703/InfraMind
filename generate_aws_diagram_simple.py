"""
Generate AWS Architecture Diagram for InfraMind
Refined version with improved governance gating and clearer flows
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

# Configure diagram
graph_attr = {
    "fontsize": "14",
    "bgcolor": "white",
    "pad": "0.5",
    "splines": "ortho"
}

with Diagram("InfraMind - Autonomous AI Control Plane", 
             filename="inframind_aws_architecture",
             direction="TB",
             graph_attr=graph_attr,
             show=False):
    
    # Data Plane - Renamed for clarity
    with Cluster("Data Plane\n(Prototype: Lambda/ECS Sample Workload)"):
        alb = ELB("Application\nLoad Balancer")
        data_lambda = Lambda("Lambda\nInference\nFunctions")
        data_ecs = ECS("ECS\nInference\nTasks")
        
        alb >> [data_lambda, data_ecs]
    
    # Observability & Event Layer
    cloudwatch = Cloudwatch("CloudWatch\nMetrics & Alarms")
    eventbridge = Eventbridge("EventBridge\nEvent Router")
    
    data_lambda >> Edge(label="metrics") >> cloudwatch
    data_ecs >> Edge(label="metrics") >> cloudwatch
    cloudwatch >> Edge(label="alarm triggers") >> eventbridge
    
    # Governance Plane - Strengthened gating
    with Cluster("Governance Plane\n(Safety & Budget Enforcement)"):
        ssm = SystemsManager("SSM Parameter Store\nBudget Limits\nSLA Thresholds")
        iam = IAM("IAM\nPermission\nBoundaries")
        cost_api = Lambda("Cost Explorer API\nReal-time Cost")
        quota_api = Lambda("Service Quotas API\nCapacity Limits")
    
    # Control Plane
    with Cluster("Control Plane\n(Autonomous Agent)"):
        step_functions = StepFunctions("Step Functions\nAgent Orchestration")
        
        obs = Lambda("Observation\nEngine")
        governance_check = Lambda("Governance\nValidator")
        reason = Lambda("Reasoning\nEngine")
        experiment = Lambda("Experiment\nEngine")
        action = Lambda("Action\nExecutor")
        explain = Lambda("Explanation\nGenerator")
        
        # Clear EventBridge → Step Functions arrow
        eventbridge >> Edge(label="trigger agent", color="blue", style="bold") >> step_functions
        
        # Agent workflow with governance gating
        step_functions >> obs
        obs >> governance_check
        
        # Governance gating - strengthened
        ssm >> Edge(label="constraints", style="dashed", color="orange") >> governance_check
        cost_api >> Edge(label="cost data", style="dashed", color="orange") >> governance_check
        quota_api >> Edge(label="quota check", style="dashed", color="orange") >> governance_check
        
        governance_check >> Edge(label="approved") >> reason
        reason >> experiment >> action
        action >> explain
        
        # IAM enforcement on action
        iam >> Edge(label="enforce limits", style="dashed", color="orange") >> action
    
    # AI Services
    bedrock = Sagemaker("Amazon Bedrock\nClaude (Reasoning)\nTitan (Embeddings)")
    reason >> Edge(label="LLM reasoning") >> bedrock
    explain >> Edge(label="generate text") >> bedrock
    
    # Learning Plane
    with Cluster("Learning Plane\n(Operational Memory)"):
        opensearch = Elasticache("OpenSearch Serverless\nVector Store (RAG)")
        dynamodb = Dynamodb("DynamoDB\nExperience Metadata")
        s3 = S3("S3\nExperiment Logs\n& Explanations")
        
        opensearch >> Edge(label="retrieve experiences", style="dashed") >> reason
        explain >> Edge(label="store experience") >> opensearch
        explain >> Edge(label="store metadata") >> dynamodb
        experiment >> Edge(label="log experiments") >> s3
    
    # Clean action/rollback arrows
    action >> Edge(label="modify infrastructure\n(with auto-rollback)", color="red", style="bold") >> [data_lambda, data_ecs]

print("✅ AWS Architecture diagram generated: inframind_aws_architecture.png")
