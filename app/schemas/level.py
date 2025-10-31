"""Level schema for request/response validation."""
from marshmallow import fields, validate, validates_schema, ValidationError
from .base import BaseSchema

class LevelBaseSchema(BaseSchema):
    """Base schema for level data."""
    
    name = fields.Str(
        required=True,
        validate=validate.Length(min=1, max=50),
        metadata={"description": "Name of the level (e.g., 'Grade 10', 'Form 1')"}
    )
    
    code = fields.Str(
        required=True,
        validate=validate.Length(min=1, max=20),
        metadata={"description": "Short code for the level (e.g., 'G10', 'F1')"}
    )
    
    description = fields.Str(
        required=False,
        validate=validate.Length(max=255),
        metadata={"description": "Optional description of the level"}
    )
    
    is_active = fields.Boolean(
        required=False,
        dump_default=True,
        metadata={"description": "Whether the level is currently active"}
    )
    
    display_order = fields.Integer(
        required=False,
        validate=validate.Range(min=0),
        metadata={"description": "Order in which the level should be displayed"}
    )
    
    @validates_schema
    def validate_level_data(self, data, **kwargs):
        """Validate level data."""
        # Add any custom validation logic here
        pass


class LevelCreateSchema(LevelBaseSchema):
    """Schema for creating a new level."""
    pass


class LevelUpdateSchema(BaseSchema):
    """Schema for updating an existing level.
    
    All fields are optional for updates.
    """
    name = fields.Str(
        required=False,
        validate=validate.Length(min=1, max=50),
        metadata={"description": "Name of the level"}
    )
    
    code = fields.Str(
        required=False,
        validate=validate.Length(min=1, max=20),
        metadata={"description": "Short code for the level"}
    )
    
    description = fields.Str(
        required=False,
        validate=validate.Length(max=255),
        metadata={"description": "Optional description"}
    )
    
    is_active = fields.Boolean(
        required=False,
        metadata={"description": "Whether the level is currently active"}
    )
    
    display_order = fields.Integer(
        required=False,
        validate=validate.Range(min=0),
        metadata={"description": "Display order of the level"}
    )


class LevelResponseSchema(LevelBaseSchema):
    """Schema for level response (read operations)."""
    level_id = fields.Int(dump_only=True)
    created_at = fields.DateTime(dump_only=True)
    updated_at = fields.DateTime(dump_only=True)
    
    class Meta:
        """Meta options for the schema."""
        fields = ('level_id', 'name', 'code', 'description', 'is_active', 
                 'display_order', 'created_at', 'updated_at')
        ordered = True


# Schema instances for different operations
level_create_schema = LevelCreateSchema()
level_update_schema = LevelUpdateSchema()
level_response_schema = LevelResponseSchema()
levels_response_schema = LevelResponseSchema(many=True)
