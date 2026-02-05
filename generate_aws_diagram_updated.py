"""
Generate UPDATED AWS Architecture Diagram for InfraMind
Includes: Safe Mode, Predictive Forecasting, Anomaly Detection, Cost Attribution
Optimized for PowerPoint slide (horizontal layout)
"""

from diagrams import Diagram, Cluster, Edge
from diagrams.aws.compute import Lambda, ECS
from diagrams.aws.integration import Eventbridge, SQS, StepFunctions
from diagrams.aws.ml import Sagemaker  # Using as proxy for Bedrock
from diagrams.aws.database import Dynamodb, Elasticache
from diagrams.aws.storage import S3
from diagrams.aws.management import Cloudwatch, SystemsManager
from diagrams.aws.security import IAM, KMS
from diagrams.aws.network import ELB, CloudFront

# Configure diagram for horizontal layout (PPT optimized - LARGE TEXT)
graph_attr = {
    "fontsize": "32",
    "bgcolor": "white",
    "pad": "1.5",
    "splines": "ortho",
    "rankdir": "LR",  # Left to Right
    "nodesep": "2.0",
    "ranksep": "3.5",
    "dpi": "150"
}

node_attr = {
    "fontsize": "24",
    "height": "1.8",
    "width": "3.0",
    "fontname": "Arial Bold"
}

edge_attr = {
    "fontsize": "20",
    "fontname": "Arial"
}

with Diagram("InfraMind Architecture", 
             filename="inframind_aws_architecture_updated",
             direction="LR",
             graph_attr=graph_attr,
             node_attr=node_attr,
             edge_attr=edge_attr,
             show=False):
    
    # LEFT: Data Plane & Observability
    with Cluster("Data Plane (Demo Workload)"):
        alb = ELB("Load Balancer")
        data_lambda = Lambda("Lambda API")
        data_ecs = ECS("Bedrock Inference")
        
        alb >> [data_lambda, data_ecs]
    
    cloudwatch = Cloudwatch("CloudWatch")
    eventbridge = Eventbridge("EventBridge")
    
    data_lambda >> Edge(label="metrics") >> cloudwatch
    data_ecs >> Edge(label="metrics") >> cloudwatch
    cloudwatch >> Edge(label="triggers", color="blue", style="bold") >> eventbridge
    
    # CENTER: Control Plane (UPDATED with new features)
    with Cluster("Control Plane (Agent Brain)"):
        step_functions = StepFunctions("Step Functions")
        
        with Cluster("Agent Workflow"):
            obs = Lambda("Observe")
            validate = Lambda("Validate")
            anomaly = Lambda("Anomaly Detect")
            forecast = Lambda("Forecast")
            retrieve = Lambda("Retrieve RAG")
            reason = Lambda("Reason")
            experiment = Lambda("Experiment")
            decide = Lambda("Decide")
            execute = Lambda("Execute")
            explain = Lambda("Explain")
            learn = Lambda("Learn")
            
            # EventBridge → Step Functions (clear trigger)
            eventbridge >> Edge(label="event trigger", color="blue", style="bold") >> step_functions
            
            # Enhanced workflow
            step_functions >> obs
            obs >> validate
            validate >> anomaly
            anomaly >> forecast
            forecast >> retrieve
            retrieve >> reason
            reason >> experiment
            experiment >> decide
            decide >> execute
            execute >> explain
            explain >> learn
    
    # TOP: Governance Plane (ENHANCED)
    with Cluster("Governance Plane"):
        ssm = SystemsManager("SSM Parameters")
        cost_api = Lambda("Cost Explorer")
        quota_api = Lambda("Service Quotas")
        iam = IAM("IAM")
        
        # Governance enforcement (strengthened)
        ssm >> Edge(label="constraints", style="dashed", color="orange") >> validate
        cost_api >> Edge(label="cost data", style="dashed", color="orange") >> validate
        cost_api >> Edge(label="attribution", style="dashed", color="orange") >> reason
        quota_api >> Edge(label="quotas", style="dashed", color="orange") >> validate
        iam >> Edge(label="enforce", style="dashed", color="red") >> execute
    
    # BOTTOM: Learning Plane (ENHANCED)
    with Cluster("Learning Plane"):
        opensearch = Elasticache("OpenSearch")
        dynamodb = Dynamodb("DynamoDB")
        s3 = S3("S3 Logs")
        
        # RAG retrieval
        opensearch >> Edge(label="similar experiences", style="dashed", color="purple") >> retrieve
        
        # Learning storage
        learn >> Edge(label="store experience") >> opensearch
        learn >> Edge(label="store metadata") >> dynamodb
        learn >> Edge(label="audit log") >> s3
        experiment >> Edge(label="experiment results") >> s3
    
    # AI Services (Bedrock)
    bedrock = Sagemaker("Bedrock LLM")
    reason >> Edge(label="LLM reasoning", color="green") >> bedrock
    explain >> Edge(label="generate explanation", color="green") >> bedrock
    
    # Action execution (with Safe Mode)
    execute >> Edge(label="modify infra", color="red", style="bold") >> [data_lambda, data_ecs]
    
    # Dashboard (NEW)
    with Cluster("Dashboard"):
        s3_ui = S3("S3 Static")
        cloudfront_ui = CloudFront("CloudFront")
        
        s3_ui >> cloudfront_ui
    
    # Dashboard reads from Learning Plane
    dynamodb >> Edge(label="history", style="dotted") >> cloudfront_ui
    opensearch >> Edge(label="memory", style="dotted") >> cloudfront_ui

print("✅ Updated AWS Architecture diagram generated: inframind_aws_architecture_updated.png")
print("📊 Includes: Safe Mode, Predictive Forecasting, Anomaly Detection, Cost Attribution")
