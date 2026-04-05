import grpc
from concurrent import futures
import sys
import os
from pathlib import Path
from dotenv import load_dotenv
import torch
import numpy as np

# Add parent and generated proto files to path FIRST (index 0)
filter_dir = Path(__file__).parent.parent
sys.path.insert(0, str(filter_dir / "generated"))
sys.path.insert(0, str(filter_dir))

load_dotenv()

from filter.v1 import filter_pb2
from filter.v1 import filter_pb2_grpc
import config

# Import YOUR existing, correct PyTorch loader with LoRA support!
from services.model_factory import load_production_model
from transformers import AutoTokenizer

from inference_services.classification_utils import (
    create_chunks,
    prepare_chunk_inputs,
    process_chunk_predictions,
    aggregate_chunk_results
)

class FilterServiceServicer(filter_pb2_grpc.FilterServiceServicer):
    def __init__(self):
        print("[SERVER] Initializing FilterServiceServicer...")
        
        self.model_name = os.environ.get("MODEL_NAME", config.MODEL_NAME)
        self.max_length = int(os.environ.get("max_token_length", config.MAX_LENGTH))
        self.overlap = int(os.environ.get("overlap", 32))
        self.threshold = float(os.environ.get("threshold", 0.5))
        
        print(f"[SERVER] Configuration loaded.")
        print(f"[SERVER] Loading PyTorch model with LoRA adapters...")
        
        # Use your factory to build the model, attach LoRA, and load weights
        self.model = load_production_model(force_download=False)
        self.model.eval()  # Ensure dropout layers are disabled for inference
        
        print(f"[SERVER] Loading Hugging Face tokenizer...")
        self.tokenizer = AutoTokenizer.from_pretrained(self.model_name)
        
        # Get special token IDs directly from the HF tokenizer
        self.cls_token_id = self.tokenizer.cls_token_id
        self.sep_token_id = self.tokenizer.sep_token_id
        self.pad_token_id = self.tokenizer.pad_token_id
        
        print(f"[SERVER] ✓ FilterServiceServicer initialized successfully")
    
    def _classify_single(self, message: str) -> dict:
        """Core classification logic for a single message."""
        
        # Safely tokenize using standard Hugging Face methods (no special tokens yet)
        tokens = self.tokenizer.encode(message, add_special_tokens=False)

        if len(tokens) == 0:
            return {
                "category": "neutral",
                "category_confidence": 1.0,
                "severity": "none",
                "severity_confidence": 1.0,
                "is_risk": False,
                "all_responses": "",
            }

        chunks = create_chunks(tokens, self.max_length, self.overlap)
        category_labels = {v: k for k, v in config.CATEGORY_MAP.items()}
        severity_labels = {v: k for k, v in config.SEVERITY_MAP.items()}

        chunk_results = []
        
        # Detect which device the model was loaded onto
        device = next(self.model.parameters()).device

        for chunk in chunks:
            input_ids, attention_mask = prepare_chunk_inputs(
                chunk, self.cls_token_id, self.sep_token_id,
                self.pad_token_id, self.max_length,
            )
            
            # --- PYTORCH INFERENCE ---
            with torch.no_grad():
                # Fix UserWarning: Convert to numpy array first for speed
                input_tensor = torch.from_numpy(np.array([input_ids])).to(device)
                mask_tensor = torch.from_numpy(np.array([attention_mask])).to(device)
                
                # Execute the model
                outputs = self.model(input_ids=input_tensor, attention_mask=mask_tensor)
                
                # Robust unpacking: Handle dicts, tuples, or ModelOutput objects
                if isinstance(outputs, dict):
                    category_logits = outputs['category_logits'].cpu().numpy()
                    severity_logits = outputs['severity_logits'].cpu().numpy()
                elif hasattr(outputs, 'logits'):
                    # If it's a standard HF-style output but customized
                    category_logits = outputs.logits[0].cpu().numpy()
                    severity_logits = outputs.logits[1].cpu().numpy()
                else:
                    # If it's a tuple with more than 2 elements (like hidden states)
                    # We only take the first two (category and severity)
                    category_logits = outputs[0].cpu().numpy()
                    severity_logits = outputs[1].cpu().numpy()
            # -------------------------
            # -------------------------

            result = process_chunk_predictions(
                category_logits, severity_logits,
                category_labels, severity_labels, config.RISK_CATEGORIES,
            )
            chunk_results.append(result)

        return aggregate_chunk_results(chunk_results, self.threshold)

    def _result_to_response(self, result: dict) -> "filter_pb2.ClassifyResponse":
        return filter_pb2.ClassifyResponse(
            category=result["category"],
            category_confidence=result["category_confidence"],
            severity=result["severity"],
            severity_confidence=result["severity_confidence"],
            is_risk=result["is_risk"],
            all_responses=result["all_responses"],
        )

    def ClassifyMessage(self, request, context):
        print(f"[REQUEST] Received classification request")
        try:
            message = request.message
            final_result = self._classify_single(message)
            return self._result_to_response(final_result)
        except Exception as e:
            print(f"[ERROR] Failed to process message: {str(e)}")
            context.set_code(grpc.StatusCode.INTERNAL)
            context.set_details(f"Error processing message: {str(e)}")
            return filter_pb2.ClassifyResponse()

    _SAFE_DEFAULT = {
        "category": "neutral", "category_confidence": 0.0,
        "severity": "none", "severity_confidence": 0.0,
        "is_risk": False, "all_responses": "",
    }

    def ClassifyMessages(self, request, context):
        messages = list(request.messages)
        if not messages:
            return filter_pb2.BatchClassifyResponse(results=[])

        results = []
        for i, message in enumerate(messages):
            try:
                result = self._classify_single(message)
                results.append(self._result_to_response(result))
            except Exception as e:
                print(f"[BATCH] Message {i+1} failed: {e}")
                results.append(self._result_to_response(self._SAFE_DEFAULT))

        return filter_pb2.BatchClassifyResponse(results=results)

def serve():
    print("[SERVER] Starting gRPC server on port 50051...")
    server = grpc.server(futures.ThreadPoolExecutor(max_workers=10))
    filter_pb2_grpc.add_FilterServiceServicer_to_server(FilterServiceServicer(), server)
    server.add_insecure_port('[::]:50051')
    server.start()
    server.wait_for_termination()

if __name__ == '__main__':
    serve()