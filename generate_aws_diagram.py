"""
Generate AWS Architecture Diagram for InfraMind
Uses the diagrams library to create a visual representation
"""

from diagrams import Diagram, Cluster, Edge
from diagrams.aws.compute import Lambda, ECS
from diagrams.aws.integration import Eventbridge, SQS, StepFunctions
from diagrams.aws.ml import Bedrock
from diagrams.aws.database import DynamoDB, Elasticache
from diagrams.aws.storage import S3
from diagrams.aws.management import Cloudwatch, SystemsManager
from diagrams.aws.security import IAM, KMS
from diagrams.aws.network import ALB
from diagrams.custom import Custom

# Configure diagram
graph_attr = {
    "fontsize": "16",
    "bgcolor": "white",
    "pad": "0.5",
    "splines": "ortho",
    "nodesep": "0.8",
    "ranksep": "1.0"
}

with Diagram("InfraMind - AWS Architecture", 
             filename="inframind_architecture",
             direction="TB",
             graph_attr=graph_attr,
             show=False):
    
    # Data Plane
    with Cluster("Data Plane\n(Sample Inference Workload)"):
        alb = ALB("Application\nLoad Balancer")
        lambda_inference = Lambda("Lambda\nInference")
        ecs_inference = ECS("ECS\nInference Tasks")
        
        alb >> Edge(label="routes") >> [lambda_inference, ecs_inference]
    
    # Observability & Events
    with Cluster("Event & Observability Layer"):
        cloudwatch = Cloudwatch("CloudWatch\nMetrics & Alarms")
        eventbridge = Eventbridge("EventBridge\nEvent Routing")
        sqs = SQS("SQS\nDecision Buffer")
        
        lambda_inference >> Edge(label="metrics") >> cloudwatch
        ecs_inference >> Edge(label="metrics") >> cloudwatch
        cloudwatch >> Edge(label="alarms") >> eventbridge
    
    # Control Plane
    with Cluster("Control Plane\n(Autonomous Agent)"):
        step_functions = StepFunctions("Step Functions\nAgent Workflow")
        
        with Cluster("Lambda Functions"):
            obs_lambda = Lambda("Observation\nEngine")
            reason_lambda = Lambda("Reasoning\nEngine")
            exp_lambda = Lambda("Experiment\nEngine")
            action_lambda = Lambda("Action\nExecutor")
            explain_lambda = Lambda("Explanation\nGenerator")
        
        eventbridge >> Edge(label="trigger") >> step_functions
        step_functions >> obs_lambda >> reason_lambda >> exp_lambda >> action_lambda >> explain_lambda
    
    # AI Services
    with Cluster("AI Services"):
        bedrock = Bedrock("Amazon Bedrock\nClaude (Reasoning)\nTitan (Embeddings)")
        
        reason_lambda >> Edge(label="LLM reasoning") >> bedrock
        explain_lambda >> Edge(label="generate text") >> bedrock
    
    # Learning Plane
    with Cluster("Learning Plane\n(Operational Memory)"):
        opensearch = Elasticache("OpenSearch\nServerless\n(Vector Store)")
        dynamodb = DynamoDB("DynamoDB\nExperience\nMetadata")
        s3 = S3("S3\nExperiment Logs\n& Explanations")
        
        opensearch >> Edge(label="RAG retrieval", style="dashed") >> reason_lambda
        explain_lambda >> Edge(label="store experience") >> opensearch
        explain_lambda >> Edge(label="store metadata") >> dynamodb
        exp_lambda >> Edge(label="log experiments") >> s3
    
    # Governance Plane
    with Cluster("Governance Plane\n(Safety & Budget)"):
        ssm = SystemsManager("Systems Manager\nParameter Store\n(Policies & Limits)")
        cost_explorer = Lambda("Cost Explorer\nAPI\n(Real-time Cost)")
        iam = IAM("IAM\nPermission\nBoundaries")
        kms = KMS("KMS\nEncryption")
        
        ssm >> Edge(label="constraints", style="dashed") >> obs_lambda
        cost_explorer >> Edge(label="cost data", style="dashed") >> obs_lambda
        iam >> Edge(label="enforce", style="dashed") >> action_lambda
    
    # Action feedback loop
    action_lambda >> Edge(label="modify infrastructure", color="red") >> [lambda_inference, ecs_inference]

print("✅ AWS Architecture diagram generated: inframind_architecture.png")
