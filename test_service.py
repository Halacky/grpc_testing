"""
Automated tests for gRPC service
Run: pytest test_service.py -v
"""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '.'))

import grpc
import pytest
from protos import model_pb2
from protos import model_pb2_grpc


@pytest.fixture
def grpc_channel():
    """Fixture for creating gRPC channel"""
    server_address = os.getenv('GRPC_SERVER', 'localhost:50051')
    channel = grpc.insecure_channel(server_address)
    yield channel
    channel.close()


@pytest.fixture
def stub(grpc_channel):
    """Fixture for creating gRPC stub"""
    return model_pb2_grpc.PredictionServiceStub(grpc_channel)


class TestHealthEndpoint:
    """Tests for Health endpoint"""
    
    def test_health_returns_ok_status(self, stub):
        """Verify Health returns 'ok' status"""
        request = model_pb2.HealthRequest()
        response = stub.Health(request)
        
        assert response.status == "ok"
    
    def test_health_returns_model_version(self, stub):
        """Verify Health returns model version"""
        request = model_pb2.HealthRequest()
        response = stub.Health(request)
        
        assert response.model_version is not None
        assert len(response.model_version) > 0
        assert response.model_version.startswith('v')
    
    def test_health_response_time(self, stub):
        """Verify Health endpoint response time"""
        import time
        
        request = model_pb2.HealthRequest()
        start = time.time()
        response = stub.Health(request)
        elapsed = time.time() - start
        
        assert elapsed < 1.0  # Should respond in less than 1 second


class TestPredictEndpoint:
    """Tests for Predict endpoint"""
    
    def test_predict_returns_prediction(self, stub):
        """Verify Predict returns prediction"""
        request = model_pb2.PredictRequest(features=[5.1, 3.5, 1.4, 0.2])
        response = stub.Predict(request)
        
        assert response.prediction is not None
        assert len(response.prediction) > 0
    
    def test_predict_returns_confidence(self, stub):
        """Verify Predict returns confidence"""
        request = model_pb2.PredictRequest(features=[5.1, 3.5, 1.4, 0.2])
        response = stub.Predict(request)
        
        assert response.confidence >= 0.0
        assert response.confidence <= 1.0
    
    def test_predict_returns_model_version(self, stub):
        """Verify Predict returns model version"""
        request = model_pb2.PredictRequest(features=[5.1, 3.5, 1.4, 0.2])
        response = stub.Predict(request)
        
        assert response.model_version is not None
        assert len(response.model_version) > 0
    
    def test_predict_with_different_features(self, stub):
        """Testing with different feature sets"""
        test_cases = [
            [5.1, 3.5, 1.4, 0.2],  # Setosa
            [6.7, 3.0, 5.2, 2.3],  # Versicolor
            [6.3, 2.9, 5.6, 1.8],  # Virginica
        ]
        
        for features in test_cases:
            request = model_pb2.PredictRequest(features=features)
            response = stub.Predict(request)
            
            assert response.prediction is not None
            assert response.confidence > 0.0
    
    def test_predict_empty_features_error(self, stub):
        """Verify handling of empty feature array"""
        request = model_pb2.PredictRequest(features=[])
        
        with pytest.raises(grpc.RpcError) as exc_info:
            response = stub.Predict(request)
        
        assert exc_info.value.code() == grpc.StatusCode.INVALID_ARGUMENT
    
    def test_predict_consistency(self, stub):
        """Verify prediction consistency"""
        features = [5.1, 3.5, 1.4, 0.2]
        
        # Make multiple requests with same features
        predictions = []
        for _ in range(3):
            request = model_pb2.PredictRequest(features=features)
            response = stub.Predict(request)
            predictions.append(response.prediction)
        
        # All predictions should be the same
        assert len(set(predictions)) == 1


class TestIntegration:
    """Integration tests"""
    
    def test_health_and_predict_sequence(self, stub):
        """Verify Health -> Predict sequence"""
        # Health check
        health_request = model_pb2.HealthRequest()
        health_response = stub.Health(health_request)
        assert health_response.status == "ok"
        
        # Predict
        predict_request = model_pb2.PredictRequest(features=[5.1, 3.5, 1.4, 0.2])
        predict_response = stub.Predict(predict_request)
        assert predict_response.prediction is not None
        
        # Model versions should match
        assert health_response.model_version == predict_response.model_version
    
    def test_multiple_concurrent_predictions(self, stub):
        """Test concurrent predictions"""
        import concurrent.futures
        
        def make_prediction(features):
            request = model_pb2.PredictRequest(features=features)
            return stub.Predict(request)
        
        test_features = [
            [5.1, 3.5, 1.4, 0.2],
            [6.7, 3.0, 5.2, 2.3],
            [6.3, 2.9, 5.6, 1.8],
        ] * 10  # 30 requests
        
        with concurrent.futures.ThreadPoolExecutor(max_workers=10) as executor:
            futures = [executor.submit(make_prediction, f) for f in test_features]
            results = [f.result() for f in concurrent.futures.as_completed(futures)]
        
        assert len(results) == len(test_features)
        assert all(r.prediction is not None for r in results)


if __name__ == '__main__':
    pytest.main([__file__, '-v', '--tb=short'])