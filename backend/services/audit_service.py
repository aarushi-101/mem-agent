import logging
import json
from typing import Dict, Any, List, Optional
from datetime import datetime, timedelta
from pathlib import Path
import asyncio
from concurrent.futures import ThreadPoolExecutor
import uuid

from models.name_match_models import AuditLogEntry, NameMatchRequest, NameMatchResult

logger = logging.getLogger(__name__)


class AuditService:
    """
    Comprehensive audit logging service for name matching operations
    Provides structured logging, audit trails, and compliance reporting
    """
    
    def __init__(self, log_directory: str = "audit_logs"):
        self.log_directory = Path(log_directory)
        self.log_directory.mkdir(exist_ok=True)
        
        # Initialize audit logger separate from application logger
        self.audit_logger = logging.getLogger("name_match_audit")
        self.audit_logger.setLevel(logging.INFO)
        
        # Create audit log file handler with rotation
        audit_log_file = self.log_directory / "name_match_audit.log"
        file_handler = logging.FileHandler(audit_log_file)
        file_handler.setLevel(logging.INFO)
        
        # JSON formatter for structured logging
        formatter = logging.Formatter('%(message)s')
        file_handler.setFormatter(formatter)
        
        # Add handler if not already added
        if not self.audit_logger.handlers:
            self.audit_logger.addHandler(file_handler)
        
        # Thread executor for async logging
        self.executor = ThreadPoolExecutor(max_workers=2)
        
        # In-memory cache for recent audit entries (for quick retrieval)
        self._recent_entries: List[AuditLogEntry] = []
        self._max_cache_size = 1000
    
    async def log_request_received(
        self,
        context_id: str,
        request: NameMatchRequest,
        client_ip: Optional[str] = None
    ) -> None:
        """Log when a name match request is received"""
        await self._log_event(
            context_id=context_id,
            event_type="REQUEST_RECEIVED",
            event_data={
                "source_name_length": len(request.source_name),
                "target_name_length": len(request.target_name),
                "client_identifier": request.client_identifier,
                "has_context_id": bool(request.context_id),
                "request_validation": "PASSED"
            },
            client_identifier=request.client_identifier,
            ip_address=client_ip
        )
    
    async def log_external_service_call(
        self,
        context_id: str,
        endpoint_url: str,
        attempt: int,
        success: bool,
        response_time_ms: Optional[int] = None,
        error_message: Optional[str] = None,
        client_identifier: Optional[str] = None
    ) -> None:
        """Log external service API calls"""
        event_data = {
            "endpoint_url": endpoint_url,
            "attempt": attempt,
            "success": success,
            "response_time_ms": response_time_ms
        }
        
        if error_message:
            event_data["error_message"] = error_message
        
        await self._log_event(
            context_id=context_id,
            event_type="EXTERNAL_SERVICE_CALL",
            event_data=event_data,
            client_identifier=client_identifier
        )
    
    async def log_decision_made(
        self,
        context_id: str,
        raw_match_percentage: float,
        match_category: str,
        recommended_action: str,
        threshold_config_summary: Dict[str, float],
        client_identifier: Optional[str] = None
    ) -> None:
        """Log threshold-based decision making"""
        await self._log_event(
            context_id=context_id,
            event_type="DECISION_MADE",
            event_data={
                "raw_match_percentage": raw_match_percentage,
                "match_category": match_category,
                "recommended_action": recommended_action,
                "threshold_config": threshold_config_summary
            },
            client_identifier=client_identifier
        )
    
    async def log_request_completed(
        self,
        context_id: str,
        result: NameMatchResult,
        processing_duration_ms: int
    ) -> None:
        """Log successful request completion"""
        await self._log_event(
            context_id=context_id,
            event_type="REQUEST_COMPLETED",
            event_data={
                "status": result.status.value,
                "match_category": result.match_category.value,
                "recommended_action": result.recommended_action.value,
                "raw_match_percentage": result.raw_match_percentage,
                "processing_duration_ms": processing_duration_ms,
                "external_service_response_time_ms": result.external_service_metadata.get("response_time_ms")
            },
            client_identifier=result.client_identifier
        )
    
    async def log_request_failed(
        self,
        context_id: str,
        error_type: str,
        error_message: str,
        processing_duration_ms: Optional[int] = None,
        client_identifier: Optional[str] = None
    ) -> None:
        """Log failed request processing"""
        await self._log_event(
            context_id=context_id,
            event_type="REQUEST_FAILED",
            event_data={
                "error_type": error_type,
                "error_message": error_message,
                "processing_duration_ms": processing_duration_ms
            },
            client_identifier=client_identifier
        )
    
    async def log_configuration_access(
        self,
        client_identifier: Optional[str],
        config_type: str,
        success: bool
    ) -> None:
        """Log configuration access attempts"""
        await self._log_event(
            context_id=f"config_access_{uuid.uuid4()}",
            event_type="CONFIGURATION_ACCESS",
            event_data={
                "config_type": config_type,
                "success": success,
                "client_requested": client_identifier or "default"
            },
            client_identifier=client_identifier
        )
    
    async def log_security_event(
        self,
        event_subtype: str,
        details: Dict[str, Any],
        client_ip: Optional[str] = None,
        severity: str = "INFO"
    ) -> None:
        """Log security-related events"""
        await self._log_event(
            context_id=f"security_{uuid.uuid4()}",
            event_type="SECURITY_EVENT",
            event_data={
                "subtype": event_subtype,
                "severity": severity,
                "details": details
            },
            ip_address=client_ip
        )
    
    async def _log_event(
        self,
        context_id: str,
        event_type: str,
        event_data: Dict[str, Any],
        client_identifier: Optional[str] = None,
        user_identifier: Optional[str] = None,
        ip_address: Optional[str] = None
    ) -> None:
        """Internal method to log audit events"""
        
        audit_entry = AuditLogEntry(
            context_id=context_id,
            event_type=event_type,
            event_data=event_data,
            client_identifier=client_identifier,
            user_identifier=user_identifier,
            ip_address=ip_address
        )
        
        # Add to recent entries cache
        self._recent_entries.append(audit_entry)
        if len(self._recent_entries) > self._max_cache_size:
            self._recent_entries.pop(0)
        
        # Write to audit log asynchronously
        loop = asyncio.get_event_loop()
        await loop.run_in_executor(self.executor, self._write_audit_log, audit_entry)
    
    def _write_audit_log(self, audit_entry: AuditLogEntry) -> None:
        """Write audit entry to log file (runs in thread executor)"""
        try:
            audit_json = {
                "timestamp": audit_entry.timestamp.isoformat(),
                "context_id": audit_entry.context_id,
                "event_type": audit_entry.event_type,
                "event_data": audit_entry.event_data,
                "client_identifier": audit_entry.client_identifier,
                "user_identifier": audit_entry.user_identifier,
                "ip_address": audit_entry.ip_address
            }
            
            self.audit_logger.info(json.dumps(audit_json, default=str))
            
        except Exception as e:
            logger.error(f"Failed to write audit log entry: {e}")
    
    async def get_recent_entries(
        self,
        limit: int = 100,
        context_id: Optional[str] = None,
        event_type: Optional[str] = None,
        client_identifier: Optional[str] = None
    ) -> List[AuditLogEntry]:
        """Get recent audit entries from cache with filtering"""
        
        entries = self._recent_entries.copy()
        
        # Apply filters
        if context_id:
            entries = [e for e in entries if e.context_id == context_id]
        
        if event_type:
            entries = [e for e in entries if e.event_type == event_type]
        
        if client_identifier:
            entries = [e for e in entries if e.client_identifier == client_identifier]
        
        # Sort by timestamp (most recent first) and limit
        entries.sort(key=lambda x: x.timestamp, reverse=True)
        return entries[:limit]
    
    async def get_audit_summary(
        self,
        start_time: Optional[datetime] = None,
        end_time: Optional[datetime] = None
    ) -> Dict[str, Any]:
        """Get audit summary statistics"""
        
        if not start_time:
            start_time = datetime.utcnow() - timedelta(hours=24)
        if not end_time:
            end_time = datetime.utcnow()
        
        # Filter entries by time range
        entries = [
            e for e in self._recent_entries
            if start_time <= e.timestamp <= end_time
        ]
        
        # Calculate summary statistics
        total_events = len(entries)
        event_types = {}
        client_activity = {}
        
        for entry in entries:
            # Count by event type
            event_types[entry.event_type] = event_types.get(entry.event_type, 0) + 1
            
            # Count by client
            client_id = entry.client_identifier or "default"
            client_activity[client_id] = client_activity.get(client_id, 0) + 1
        
        return {
            "summary_period": {
                "start_time": start_time.isoformat(),
                "end_time": end_time.isoformat(),
                "duration_hours": (end_time - start_time).total_seconds() / 3600
            },
            "total_events": total_events,
            "event_types": event_types,
            "client_activity": client_activity,
            "cache_size": len(self._recent_entries),
            "max_cache_size": self._max_cache_size
        }
    
    async def export_audit_logs(
        self,
        start_time: datetime,
        end_time: datetime,
        export_format: str = "json"
    ) -> str:
        """Export audit logs for compliance reporting"""
        
        entries = [
            e for e in self._recent_entries
            if start_time <= e.timestamp <= end_time
        ]
        
        if export_format.lower() == "json":
            export_data = {
                "export_metadata": {
                    "generated_at": datetime.utcnow().isoformat(),
                    "start_time": start_time.isoformat(),
                    "end_time": end_time.isoformat(),
                    "total_entries": len(entries)
                },
                "audit_entries": [
                    {
                        "timestamp": entry.timestamp.isoformat(),
                        "context_id": entry.context_id,
                        "event_type": entry.event_type,
                        "event_data": entry.event_data,
                        "client_identifier": entry.client_identifier,
                        "user_identifier": entry.user_identifier,
                        "ip_address": entry.ip_address
                    }
                    for entry in sorted(entries, key=lambda x: x.timestamp)
                ]
            }
            
            return json.dumps(export_data, indent=2, default=str)
        
        else:
            raise ValueError(f"Unsupported export format: {export_format}")
    
    async def cleanup_old_logs(self, retention_days: int = 90) -> Dict[str, Any]:
        """Clean up old audit log files (placeholder for file-based cleanup)"""
        cutoff_date = datetime.utcnow() - timedelta(days=retention_days)
        
        # Remove old entries from cache
        original_count = len(self._recent_entries)
        self._recent_entries = [
            e for e in self._recent_entries
            if e.timestamp > cutoff_date
        ]
        removed_count = original_count - len(self._recent_entries)
        
        logger.info(f"Cleaned up {removed_count} old audit entries from cache")
        
        return {
            "cleanup_completed_at": datetime.utcnow().isoformat(),
            "retention_days": retention_days,
            "cutoff_date": cutoff_date.isoformat(),
            "entries_removed_from_cache": removed_count,
            "remaining_entries": len(self._recent_entries)
        }


# Global audit service instance
audit_service = AuditService()