"""Template service for prompt template management"""

from typing import List, Dict, Optional

from ...database.app_database import AppDatabase


class TemplateService:
    """Service for managing prompt templates"""

    def __init__(self, db: AppDatabase):
        self.db = db

    def create_or_update_template(
        self,
        collection: str,
        template_text: str,
        created_by: Optional[str] = None
    ) -> Dict:
        """
        Create or update a prompt template for a collection
        Returns the template ID
        """
        template_id = self.db.set_collection_template(
            collection_name=collection,
            template_text=template_text,
            created_by=created_by
        )

        # Fetch and return the template
        template = self.db.get_collection_template(collection)
        if template:
            return template
        else:
            # If for some reason we can't fetch it, return minimal info
            return {
                "id": template_id,
                "collection_name": collection,
                "template_text": template_text,
                "is_active": True,
                "created_by": created_by
            }

    def get_template(self, collection: str) -> Optional[Dict]:
        """
        Get the active prompt template for a collection
        """
        return self.db.get_collection_template(collection)

    def list_templates(self) -> List[Dict]:
        """
        List all prompt templates
        """
        return self.db.list_all_templates()

    def delete_template(self, collection: str) -> bool:
        """
        Delete a prompt template for a collection
        Returns True if deleted, False if not found
        """
        return self.db.delete_collection_template(collection)

    def toggle_template_status(self, collection: str, is_active: bool) -> bool:
        """
        Enable or disable a prompt template
        Returns True if successful, False if not found
        """
        return self.db.toggle_template_status(collection, is_active)
