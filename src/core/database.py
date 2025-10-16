"""
SQLite database wrapper for WorldForge
Handles entity storage, relationships, and map pins
"""
import sqlite3
import json
import uuid
from datetime import datetime
from typing import Dict, List, Optional, Any
from pathlib import Path
from .event_bus import event_bus, Events


class Database:
    """SQLite database wrapper for WorldForge entities and relationships"""
    
    def __init__(self, db_path: str, enable_events: bool = True):
        self.db_path = db_path
        self.conn = None
        self.enable_events = enable_events
        self._in_transaction = False
        self._deferred_events = []
        self._init_database()
    
    def _init_database(self):
        """Initialize database schema"""
        self.conn = sqlite3.connect(self.db_path)
        self.conn.row_factory = sqlite3.Row
        
        cursor = self.conn.cursor()
        
        # Worlds table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS worlds (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                path TEXT NOT NULL UNIQUE,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                modified_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        # Entities table (characters, locations, events)
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS entities (
                uuid TEXT PRIMARY KEY,
                type TEXT NOT NULL,
                name TEXT NOT NULL,
                file_path TEXT NOT NULL,
                metadata_json TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                modified_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        # Map pins table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS map_pins (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                map_id TEXT NOT NULL,
                entity_uuid TEXT,
                x REAL NOT NULL,
                y REAL NOT NULL,
                color TEXT DEFAULT '#FF0000',
                icon_type TEXT DEFAULT 'circle',
                label TEXT,
                metadata_json TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (entity_uuid) REFERENCES entities(uuid)
            )
        """)
        
        # Relationships table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS relationships (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                from_uuid TEXT NOT NULL,
                to_uuid TEXT NOT NULL,
                rel_type TEXT NOT NULL,
                metadata_json TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (from_uuid) REFERENCES entities(uuid),
                FOREIGN KEY (to_uuid) REFERENCES entities(uuid)
            )
        """)
        
        # Module data table for arbitrary module persistence
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS module_data (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                module_name TEXT NOT NULL,
                entity_uuid TEXT,
                key TEXT NOT NULL,
                value_json TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                modified_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (entity_uuid) REFERENCES entities(uuid),
                UNIQUE(module_name, entity_uuid, key)
            )
        """)
        
        # Create indexes for performance
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_entities_type ON entities(type)")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_entities_name ON entities(name)")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_map_pins_map_id ON map_pins(map_id)")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_relationships_from ON relationships(from_uuid)")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_relationships_to ON relationships(to_uuid)")
        
        self.conn.commit()
    
    def create_world(self, name: str, path: str) -> int:
        """Create a new world record"""
        cursor = self.conn.cursor()
        cursor.execute("""
            INSERT INTO worlds (name, path, modified_at)
            VALUES (?, ?, ?)
        """, (name, path, datetime.now().isoformat()))
        self.conn.commit()
        return cursor.lastrowid
    
    def get_world(self, world_id: int) -> Optional[Dict]:
        """Get world by ID"""
        cursor = self.conn.cursor()
        cursor.execute("SELECT * FROM worlds WHERE id = ?", (world_id,))
        row = cursor.fetchone()
        return dict(row) if row else None
    
    def create_entity(self, entity_type: str, name: str, file_path: str, 
                     metadata: Optional[Dict] = None) -> str:
        """Create a new entity"""
        entity_uuid = str(uuid.uuid4())
        metadata_json = json.dumps(metadata) if metadata else None
        
        cursor = self.conn.cursor()
        cursor.execute("""
            INSERT INTO entities (uuid, type, name, file_path, metadata_json, modified_at)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (entity_uuid, entity_type, name, file_path, metadata_json, 
              datetime.now().isoformat()))
        self.conn.commit()
        
        # Publish data-level event
        self._publish_event(Events.DB_ENTITY_CREATED,
                          entity_uuid=entity_uuid,
                          entity_type=entity_type,
                          name=name,
                          file_path=file_path,
                          metadata=metadata)
        
        return entity_uuid
    
    def get_entity(self, entity_uuid: str) -> Optional[Dict]:
        """Get entity by UUID"""
        cursor = self.conn.cursor()
        cursor.execute("SELECT * FROM entities WHERE uuid = ?", (entity_uuid,))
        row = cursor.fetchone()
        if row:
            result = dict(row)
            if result['metadata_json']:
                result['metadata'] = json.loads(result['metadata_json'])
            return result
        return None
    
    def get_entities_by_type(self, entity_type: str) -> List[Dict]:
        """Get all entities of a specific type"""
        cursor = self.conn.cursor()
        cursor.execute("SELECT * FROM entities WHERE type = ? ORDER BY name", (entity_type,))
        rows = cursor.fetchall()
        result = []
        for row in rows:
            entity = dict(row)
            if entity['metadata_json']:
                entity['metadata'] = json.loads(entity['metadata_json'])
            result.append(entity)
        return result
    
    def update_entity(self, entity_uuid: str, name: str = None, 
                     metadata: Optional[Dict] = None) -> bool:
        """Update entity name and/or metadata"""
        cursor = self.conn.cursor()
        
        updates = []
        params = []
        
        if name is not None:
            updates.append("name = ?")
            params.append(name)
        
        if metadata is not None:
            updates.append("metadata_json = ?")
            params.append(json.dumps(metadata))
        
        if updates:
            updates.append("modified_at = ?")
            params.append(datetime.now().isoformat())
            params.append(entity_uuid)
            
            query = f"UPDATE entities SET {', '.join(updates)} WHERE uuid = ?"
            cursor.execute(query, params)
            self.conn.commit()
            
            if cursor.rowcount > 0:
                # Publish data-level event
                self._publish_event(Events.DB_ENTITY_UPDATED,
                                  entity_uuid=entity_uuid,
                                  name=name,
                                  metadata=metadata)
                return True
            return False
        
        return False
    
    def delete_entity(self, entity_uuid: str) -> bool:
        """Delete entity and all related data"""
        cursor = self.conn.cursor()
        
        # Delete relationships
        cursor.execute("DELETE FROM relationships WHERE from_uuid = ? OR to_uuid = ?", 
                       (entity_uuid, entity_uuid))
        
        # Delete map pins
        cursor.execute("DELETE FROM map_pins WHERE entity_uuid = ?", (entity_uuid,))
        
        # Delete entity
        cursor.execute("DELETE FROM entities WHERE uuid = ?", (entity_uuid,))
        
        self.conn.commit()
        
        if cursor.rowcount > 0:
            # Publish data-level event
            self._publish_event(Events.DB_ENTITY_DELETED,
                              entity_uuid=entity_uuid)
            return True
        return False
    
    def create_map_pin(self, map_id: str, x: float, y: float, 
                      entity_uuid: Optional[str] = None, color: str = "#FF0000",
                      icon_type: str = "circle", label: str = "",
                      metadata: Optional[Dict] = None) -> int:
        """Create a map pin"""
        metadata_json = json.dumps(metadata) if metadata else None
        
        cursor = self.conn.cursor()
        cursor.execute("""
            INSERT INTO map_pins (map_id, entity_uuid, x, y, color, icon_type, label, metadata_json)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, (map_id, entity_uuid, x, y, color, icon_type, label, metadata_json))
        self.conn.commit()
        
        pin_id = cursor.lastrowid
        
        # Publish data-level event
        self._publish_event(Events.DB_PIN_CREATED,
                          pin_id=pin_id,
                          map_id=map_id,
                          entity_uuid=entity_uuid,
                          x=x,
                          y=y,
                          color=color,
                          icon_type=icon_type,
                          label=label,
                          metadata=metadata)
        
        return pin_id
    
    def get_map_pins(self, map_id: str) -> List[Dict]:
        """Get all pins for a map"""
        cursor = self.conn.cursor()
        cursor.execute("""
            SELECT mp.*, e.name as entity_name, e.type as entity_type
            FROM map_pins mp
            LEFT JOIN entities e ON mp.entity_uuid = e.uuid
            WHERE mp.map_id = ?
            ORDER BY mp.id
        """, (map_id,))
        rows = cursor.fetchall()
        result = []
        for row in rows:
            pin = dict(row)
            if pin['metadata_json']:
                pin['metadata'] = json.loads(pin['metadata_json'])
            result.append(pin)
        return result
    
    def update_map_pin(self, pin_id: int, x: float = None, y: float = None,
                      entity_uuid: Optional[str] = None, color: str = None,
                      label: str = None) -> bool:
        """Update map pin properties"""
        cursor = self.conn.cursor()
        
        updates = []
        params = []
        
        if x is not None:
            updates.append("x = ?")
            params.append(x)
        if y is not None:
            updates.append("y = ?")
            params.append(y)
        if entity_uuid is not None:
            updates.append("entity_uuid = ?")
            params.append(entity_uuid)
        if color is not None:
            updates.append("color = ?")
            params.append(color)
        if label is not None:
            updates.append("label = ?")
            params.append(label)
        
        if updates:
            params.append(pin_id)
            query = f"UPDATE map_pins SET {', '.join(updates)} WHERE id = ?"
            cursor.execute(query, params)
            self.conn.commit()
            
            if cursor.rowcount > 0:
                # Publish data-level event
                self._publish_event(Events.DB_PIN_UPDATED,
                                  pin_id=pin_id,
                                  x=x,
                                  y=y,
                                  entity_uuid=entity_uuid,
                                  color=color,
                                  label=label)
                return True
            return False
        
        return False
    
    def delete_map_pin(self, pin_id: int) -> bool:
        """Delete a map pin"""
        cursor = self.conn.cursor()
        cursor.execute("DELETE FROM map_pins WHERE id = ?", (pin_id,))
        self.conn.commit()
        
        if cursor.rowcount > 0:
            # Publish data-level event
            self._publish_event(Events.DB_PIN_DELETED,
                              pin_id=pin_id)
            return True
        return False
    
    def create_relationship(self, from_uuid: str, to_uuid: str, 
                          rel_type: str, metadata: Optional[Dict] = None) -> int:
        """Create a relationship between entities"""
        metadata_json = json.dumps(metadata) if metadata else None
        
        cursor = self.conn.cursor()
        cursor.execute("""
            INSERT INTO relationships (from_uuid, to_uuid, rel_type, metadata_json)
            VALUES (?, ?, ?, ?)
        """, (from_uuid, to_uuid, rel_type, metadata_json))
        self.conn.commit()
        
        relationship_id = cursor.lastrowid
        
        # Publish data-level event
        self._publish_event(Events.DB_RELATIONSHIP_CREATED,
                          relationship_id=relationship_id,
                          from_uuid=from_uuid,
                          to_uuid=to_uuid,
                          rel_type=rel_type,
                          metadata=metadata)
        
        return relationship_id
    
    def get_relationships(self, entity_uuid: str) -> List[Dict]:
        """Get all relationships for an entity"""
        cursor = self.conn.cursor()
        cursor.execute("""
            SELECT r.*, 
                   e1.name as from_name, e1.type as from_type,
                   e2.name as to_name, e2.type as to_type
            FROM relationships r
            JOIN entities e1 ON r.from_uuid = e1.uuid
            JOIN entities e2 ON r.to_uuid = e2.uuid
            WHERE r.from_uuid = ? OR r.to_uuid = ?
            ORDER BY r.rel_type, e2.name
        """, (entity_uuid, entity_uuid))
        rows = cursor.fetchall()
        result = []
        for row in rows:
            rel = dict(row)
            if rel['metadata_json']:
                rel['metadata'] = json.loads(rel['metadata_json'])
            result.append(rel)
        return result
    
    def search_entities(self, query: str, entity_type: Optional[str] = None) -> List[Dict]:
        """Search entities by name (fuzzy match)"""
        cursor = self.conn.cursor()
        
        if entity_type:
            cursor.execute("""
                SELECT * FROM entities 
                WHERE type = ? AND name LIKE ? 
                ORDER BY name
            """, (entity_type, f"%{query}%"))
        else:
            cursor.execute("""
                SELECT * FROM entities 
                WHERE name LIKE ? 
                ORDER BY name
            """, (f"%{query}%",))
        
        rows = cursor.fetchall()
        result = []
        for row in rows:
            entity = dict(row)
            if entity['metadata_json']:
                entity['metadata'] = json.loads(entity['metadata_json'])
            result.append(entity)
        return result
    
    def begin_transaction(self):
        """Begin transaction and defer events"""
        self._in_transaction = True
        self._deferred_events = []
    
    def commit_transaction(self):
        """Commit transaction and publish deferred events"""
        self.conn.commit()
        if self._in_transaction:
            for event_name, data in self._deferred_events:
                event_bus.publish(event_name, **data)
            self._deferred_events = []
            self._in_transaction = False
    
    def rollback_transaction(self):
        """Rollback transaction and clear deferred events"""
        self.conn.rollback()
        self._deferred_events = []
        self._in_transaction = False
    
    def _publish_event(self, event_name: str, **data):
        """Publish event immediately or defer if in transaction"""
        if not self.enable_events:
            return
        if self._in_transaction:
            self._deferred_events.append((event_name, data))
        else:
            event_bus.publish(event_name, **data)
    
    def delete_relationship(self, relationship_id: int) -> bool:
        """Delete a relationship"""
        cursor = self.conn.cursor()
        cursor.execute("DELETE FROM relationships WHERE id = ?", (relationship_id,))
        self.conn.commit()
        
        if cursor.rowcount > 0:
            # Publish data-level event
            self._publish_event(Events.DB_RELATIONSHIP_DELETED,
                              relationship_id=relationship_id)
            return True
        return False
    
    def set_module_data(self, module_name: str, key: str, value: Any, 
                       entity_uuid: Optional[str] = None) -> bool:
        """Store arbitrary module data"""
        cursor = self.conn.cursor()
        value_json = json.dumps(value) if value is not None else None
        
        cursor.execute("""
            INSERT OR REPLACE INTO module_data (module_name, entity_uuid, key, value_json, modified_at)
            VALUES (?, ?, ?, ?, CURRENT_TIMESTAMP)
        """, (module_name, entity_uuid, key, value_json))
        
        self.conn.commit()
        return True
    
    def get_module_data(self, module_name: str, key: str, 
                       entity_uuid: Optional[str] = None) -> Optional[Any]:
        """Retrieve module data"""
        cursor = self.conn.cursor()
        cursor.execute("""
            SELECT value_json FROM module_data 
            WHERE module_name = ? AND key = ? AND (entity_uuid = ? OR (entity_uuid IS NULL AND ? IS NULL))
        """, (module_name, key, entity_uuid, entity_uuid))
        
        row = cursor.fetchone()
        if row and row['value_json']:
            return json.loads(row['value_json'])
        return None
    
    def get_all_module_data(self, module_name: str, 
                           entity_uuid: Optional[str] = None) -> Dict:
        """Get all data for a module"""
        cursor = self.conn.cursor()
        cursor.execute("""
            SELECT key, value_json FROM module_data 
            WHERE module_name = ? AND entity_uuid = ?
        """, (module_name, entity_uuid))
        
        result = {}
        for row in cursor.fetchall():
            if row['value_json']:
                result[row['key']] = json.loads(row['value_json'])
        return result
    
    def delete_module_data(self, module_name: str, key: str = None,
                          entity_uuid: Optional[str] = None) -> bool:
        """Delete module data"""
        cursor = self.conn.cursor()
        
        if key:
            cursor.execute("""
                DELETE FROM module_data 
                WHERE module_name = ? AND key = ? AND entity_uuid = ?
            """, (module_name, key, entity_uuid))
        else:
            cursor.execute("""
                DELETE FROM module_data 
                WHERE module_name = ? AND entity_uuid = ?
            """, (module_name, entity_uuid))
        
        self.conn.commit()
        return cursor.rowcount > 0
    
    def close(self):
        """Close database connection"""
        if self.conn:
            self.conn.close()
    
    def __enter__(self):
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        self.close()
