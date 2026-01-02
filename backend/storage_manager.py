"""
Google Cloud Storage Manager
"""

import json
import os
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Any
import uuid
try:
    from google.cloud import storage
    HAS_GCS = True
except:
    HAS_GCS = False


class StorageManager:
    """Manages storage"""
    
    def __init__(self, bucket_name: str, use_local: bool = False):
        self.bucket_name = bucket_name
        self.use_local = use_local or not HAS_GCS
        
        if not self.use_local and HAS_GCS:
            try:
                self.client = storage.Client()
                self.bucket = self.client.bucket(bucket_name)
                if not self.bucket.exists():
                    self.bucket = self.client.create_bucket(bucket_name, location='US')
                print(f"✅ Using GCS bucket: {bucket_name}")
            except:
                print("⚠️ GCS failed, using local storage")
                self.use_local = True
        
        if self.use_local:
            self.local_dir = Path("storage_buckets")
            self.local_dir.mkdir(exist_ok=True)
            print(f"✅ Using local storage: {self.local_dir}")
    
    def store_object(self, topic: str, data: Dict, object_id: str = None) -> str:
        """Store object"""
        if not object_id:
            object_id = str(uuid.uuid4())
        
        complete_object = {
            **data,
            "metadata": {
                "object_id": object_id,
                "topic": topic,
                "stored_at": datetime.now().isoformat()
            }
        }
        
        if self.use_local:
            topic_dir = self.local_dir / topic
            topic_dir.mkdir(exist_ok=True)
            filepath = topic_dir / f"{object_id}.json"
            with open(filepath, 'w') as f:
                json.dump(complete_object, f, indent=2)
            return str(filepath)
        else:
            object_name = f"{topic}/{object_id}.json"
            blob = self.bucket.blob(object_name)
            blob.upload_from_string(json.dumps(complete_object, indent=2), content_type='application/json')
            return f"gs://{self.bucket_name}/{object_name}"
    
    def retrieve_objects(self, topic: str, limit: int = 10) -> List[Dict]:
        """Retrieve objects"""
        if self.use_local:
            topic_dir = self.local_dir / topic
            if not topic_dir.exists():
                return []
            files = sorted(topic_dir.glob("*.json"), key=lambda x: x.stat().st_mtime, reverse=True)[:limit]
            objects = []
            for filepath in files:
                with open(filepath, 'r') as f:
                    objects.append(json.load(f))
            return objects
        else:
            blobs = self.bucket.list_blobs(prefix=f"{topic}/", max_results=limit)
            objects = []
            for blob in blobs:
                if blob.name.endswith('.json'):
                    content = blob.download_as_string()
                    objects.append(json.loads(content))
            return objects
    
    def get_all_topics(self) -> List[str]:
        """Get all topics"""
        if self.use_local:
            if not self.local_dir.exists():
                return []
            return [d.name for d in self.local_dir.iterdir() if d.is_dir()]
        else:
            blobs = self.bucket.list_blobs(delimiter='/')
            return [prefix.rstrip('/') for prefix in blobs.prefixes]
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get statistics"""
        topics = self.get_all_topics()
        stats = {"total_topics": len(topics), "topics": {}, "total_objects": 0}
        for topic in topics:
            objects = self.retrieve_objects(topic, limit=1000)
            count = len(objects)
            stats["topics"][topic] = {"count": count}
            stats["total_objects"] += count
        return stats
