import json
import os
from typing import Dict, Optional
from datetime import datetime
import logging
from models.name_match_models import ClientThresholdConfig, ExternalServiceConfig

logger = logging.getLogger(__name__)


class ConfigurationService:
    def __init__(self, config_file_path: Optional[str] = None):
        self.config_file_path = config_file_path or os.getenv(
            "CONFIG_FILE_PATH", 
            "/Users/aarushisingh/Desktop/Langgraph-Claude_code_sdk copy/backend/config/client_configs.json"
        )
        self._client_configs: Dict[str, dict] = {}
        self._default_config = self._get_default_config()
        self._load_configurations()
    
    def _get_default_config(self) -> dict:
        """Default configuration for clients without specific settings"""
        return {
            "threshold_config": {
                "client_id": "default",
                "strong_match_min": 90.0,
                "strong_match_max": 100.0,
                "medium_match_min": 70.0,
                "medium_match_max": 89.99,
                "weak_match_min": 0.0,
                "weak_match_max": 69.99
            },
            "external_service_config": {
                "client_id": "default",
                "endpoint_url": os.getenv("DEFAULT_NAME_MATCH_API_URL", "https://api.example.com/name-match"),
                "api_key": os.getenv("DEFAULT_NAME_MATCH_API_KEY"),
                "auth_headers": {
                    "Content-Type": "application/json",
                    "Accept": "application/json"
                },
                "timeout_seconds": 30,
                "max_retries": 3,
                "retry_delay_seconds": 1
            }
        }
    
    def _load_configurations(self):
        """Load client configurations from file"""
        try:
            if os.path.exists(self.config_file_path):
                with open(self.config_file_path, 'r') as f:
                    configs = json.load(f)
                    self._client_configs = configs.get('clients', {})
                    logger.info(f"Loaded configurations for {len(self._client_configs)} clients")
            else:
                logger.warning(f"Configuration file not found: {self.config_file_path}")
                self._create_default_config_file()
        except Exception as e:
            logger.error(f"Error loading configurations: {e}")
            self._client_configs = {}
    
    def _create_default_config_file(self):
        """Create a default configuration file"""
        try:
            os.makedirs(os.path.dirname(self.config_file_path), exist_ok=True)
            default_structure = {
                "clients": {
                    "default": self._default_config,
                    "client_001": {
                        "threshold_config": {
                            "client_id": "client_001",
                            "strong_match_min": 95.0,
                            "strong_match_max": 100.0,
                            "medium_match_min": 75.0,
                            "medium_match_max": 94.99,
                            "weak_match_min": 0.0,
                            "weak_match_max": 74.99
                        },
                        "external_service_config": {
                            "client_id": "client_001",
                            "endpoint_url": "https://api.client001.com/name-match",
                            "api_key": "your_api_key_here",
                            "auth_headers": {
                                "Content-Type": "application/json",
                                "Accept": "application/json",
                                "X-Client-ID": "client_001"
                            },
                            "timeout_seconds": 45,
                            "max_retries": 5,
                            "retry_delay_seconds": 2
                        }
                    }
                },
                "metadata": {
                    "created_at": datetime.utcnow().isoformat(),
                    "version": "1.0.0"
                }
            }
            
            with open(self.config_file_path, 'w') as f:
                json.dump(default_structure, f, indent=2)
            
            self._client_configs = default_structure['clients']
            logger.info(f"Created default configuration file: {self.config_file_path}")
        except Exception as e:
            logger.error(f"Error creating default configuration file: {e}")
    
    def get_threshold_config(self, client_id: Optional[str] = None) -> ClientThresholdConfig:
        """Get threshold configuration for a client"""
        config_key = client_id if client_id and client_id in self._client_configs else "default"
        
        if config_key in self._client_configs:
            threshold_data = self._client_configs[config_key]["threshold_config"]
        else:
            threshold_data = self._default_config["threshold_config"]
        
        try:
            return ClientThresholdConfig(**threshold_data)
        except Exception as e:
            logger.error(f"Error parsing threshold config for {config_key}: {e}")
            return ClientThresholdConfig(**self._default_config["threshold_config"])
    
    def get_external_service_config(self, client_id: Optional[str] = None) -> ExternalServiceConfig:
        """Get external service configuration for a client"""
        config_key = client_id if client_id and client_id in self._client_configs else "default"
        
        if config_key in self._client_configs:
            service_data = self._client_configs[config_key]["external_service_config"]
        else:
            service_data = self._default_config["external_service_config"]
        
        try:
            return ExternalServiceConfig(**service_data)
        except Exception as e:
            logger.error(f"Error parsing external service config for {config_key}: {e}")
            return ExternalServiceConfig(**self._default_config["external_service_config"])
    
    def reload_configurations(self):
        """Reload configurations from file"""
        logger.info("Reloading configurations...")
        self._load_configurations()
    
    def get_all_client_ids(self) -> list:
        """Get list of all configured client IDs"""
        return list(self._client_configs.keys())
    
    def validate_client_config(self, client_id: str) -> Dict[str, bool]:
        """Validate a client's configuration"""
        validation_results = {
            "threshold_config_valid": False,
            "external_service_config_valid": False,
            "overall_valid": False
        }
        
        try:
            threshold_config = self.get_threshold_config(client_id)
            validation_results["threshold_config_valid"] = True
        except Exception as e:
            logger.error(f"Invalid threshold config for {client_id}: {e}")
        
        try:
            service_config = self.get_external_service_config(client_id)
            validation_results["external_service_config_valid"] = True
        except Exception as e:
            logger.error(f"Invalid external service config for {client_id}: {e}")
        
        validation_results["overall_valid"] = (
            validation_results["threshold_config_valid"] and 
            validation_results["external_service_config_valid"]
        )
        
        return validation_results


config_service = ConfigurationService()