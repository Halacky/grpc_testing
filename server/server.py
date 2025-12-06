import os
import sys
import grpc
import pickle
import logging
from concurrent import futures

# Import generated proto modules directly
# Add root directory to PYTHONPATH
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from protos import model_pb2
from protos import model_pb2_grpc

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class PredictionServiceServicer(model_pb2_grpc.PredictionServiceServicer):
    """Implementation of gRPC prediction service"""
    
    def __init__(self):
        self.model_path = os.getenv('MODEL_PATH', '/app/models/model.pkl')
        self.model_version = os.getenv('MODEL_VERSION', 'v1.0.0')
        self.model = self._load_model()
        logger.info(f"Service initialized. Model version: {self.model_version}")
    
    def _load_model(self):
        """Load ML model"""
        try:
            if os.path.exists(self.model_path):
                with open(self.model_path, 'rb') as f:
                    model = pickle.load(f)
                logger.info(f"Model successfully loaded from {self.model_path}")
                return model
            else:
                logger.warning(f"Model not found at {self.model_path}. Using fallback.")
                return None
        except Exception as e:
            logger.error(f"Error loading model: {e}")
            return None
    
    def Health(self, request, context):
        """Service health check"""
        try:
            logger.info("Health check request received")
            return model_pb2.HealthResponse(
                status="ok",
                model_version=self.model_version
            )
        except Exception as e:
            logger.error(f"Error in Health: {e}")
            context.set_code(grpc.StatusCode.INTERNAL)
            context.set_details(f"Internal server error: {str(e)}")
            return model_pb2.HealthResponse()
    
    def Predict(self, request, context):
        """Get model prediction"""
        try:
            features = list(request.features)
            logger.info(f"Predict request received. Number of features: {len(features)}")
            
            if not features:
                context.set_code(grpc.StatusCode.INVALID_ARGUMENT)
                context.set_details("Features list cannot be empty")
                return model_pb2.PredictResponse()
            
            # If model is not loaded, use fallback
            if self.model is None:
                prediction = "1" if sum(features) > 0 else "0"
                confidence = min(abs(sum(features)) / (len(features) * 10), 0.99)
                logger.info(f"Using fallback. Prediction: {prediction}")
            else:
                # Real prediction
                import numpy as np
                X = np.array(features).reshape(1, -1)
                
                prediction_value = self.model.predict(X)[0]
                prediction = str(prediction_value)
                
                # Get probability if model supports it
                if hasattr(self.model, 'predict_proba'):
                    probabilities = self.model.predict_proba(X)[0]
                    confidence = float(max(probabilities))
                else:
                    confidence = 0.95
                
                logger.info(f"Prediction: {prediction}, Confidence: {confidence:.4f}")
            
            return model_pb2.PredictResponse(
                prediction=prediction,
                confidence=confidence,
                model_version=self.model_version
            )
            
        except Exception as e:
            logger.error(f"Error in Predict: {e}")
            context.set_code(grpc.StatusCode.INTERNAL)
            context.set_details(f"Prediction error: {str(e)}")
            return model_pb2.PredictResponse()


def serve():
    """Start gRPC server"""
    port = os.getenv('PORT', '50051')
    server = grpc.server(futures.ThreadPoolExecutor(max_workers=10))
    
    model_pb2_grpc.add_PredictionServiceServicer_to_server(
        PredictionServiceServicer(), server
    )
    
    server.add_insecure_port(f'[::]:{port}')
    server.start()
    
    logger.info(f"gRPC server started on port {port}")
    
    try:
        server.wait_for_termination()
    except KeyboardInterrupt:
        logger.info("Stopping server...")
        server.stop(0)


if __name__ == '__main__':
    serve()