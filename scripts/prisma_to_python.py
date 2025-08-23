#!/usr/bin/env python3
"""
Generate SQLAlchemy models and Pydantic schemas from Prisma schema.
"""
import re
import sys
from pathlib import Path
from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass


@dataclass
class Field:
    name: str
    type: str
    is_optional: bool
    is_list: bool
    default_value: Optional[str]
    is_id: bool
    is_unique: bool
    is_updated_at: bool
    relation_target: Optional[str]
    relation_fields: List[str]
    relation_references: List[str]


@dataclass
class Model:
    name: str
    fields: List[Field]
    indices: List[str]
    unique_constraints: List[List[str]]


class PrismaParser:
    TYPE_MAPPING = {
        'String': 'str',
        'Int': 'int', 
        'Boolean': 'bool',
        'DateTime': 'datetime',
        'Float': 'float',
    }
    
    SQLALCHEMY_TYPE_MAPPING = {
        'String': 'String',
        'Int': 'Integer',
        'Boolean': 'Boolean', 
        'DateTime': 'DateTime',
        'Float': 'Float',
    }

    def parse_schema(self, schema_content: str) -> List[Model]:
        models = []
        
        # Find all model blocks
        model_pattern = r'model\s+(\w+)\s*\{([^}]+)\}'
        model_matches = re.findall(model_pattern, schema_content, re.DOTALL)
        
        for model_name, model_body in model_matches:
            fields = self._parse_fields(model_body)
            indices = self._parse_indices(model_body)
            unique_constraints = self._parse_unique_constraints(model_body)
            
            models.append(Model(
                name=model_name,
                fields=fields,
                indices=indices,
                unique_constraints=unique_constraints
            ))
        
        return models
    
    def _parse_fields(self, model_body: str) -> List[Field]:
        fields = []
        lines = [line.strip() for line in model_body.split('\n') if line.strip()]
        
        for line in lines:
            if line.startswith('//') or line.startswith('@@'):
                continue
                
            # Parse field definition
            field_match = re.match(r'(\w+)\s+([^\s@]+)(.*)$', line)
            if not field_match:
                continue
                
            field_name = field_match.group(1)
            field_type_raw = field_match.group(2)
            attributes = field_match.group(3)
            
            # Parse type
            is_optional = field_type_raw.endswith('?')
            is_list = field_type_raw.endswith('[]')
            
            field_type = field_type_raw.rstrip('?[]')
            
            # Parse attributes
            is_id = '@id' in attributes
            is_unique = '@unique' in attributes
            is_updated_at = '@updatedAt' in attributes
            
            # Parse default value
            default_match = re.search(r'@default\(([^)]+)\)', attributes)
            default_value = default_match.group(1) if default_match else None
            
            # Parse relations
            relation_match = re.search(r'@relation\(([^)]+)\)', attributes)
            relation_target = None
            relation_fields = []
            relation_references = []
            
            if relation_match:
                relation_attrs = relation_match.group(1)
                fields_match = re.search(r'fields:\s*\[([^\]]+)\]', relation_attrs)
                refs_match = re.search(r'references:\s*\[([^\]]+)\]', relation_attrs)
                
                if fields_match:
                    relation_fields = [f.strip() for f in fields_match.group(1).split(',')]
                if refs_match:
                    relation_references = [r.strip() for r in refs_match.group(1).split(',')]
                    
                # If no explicit relation type, infer from field type
                if field_type not in self.TYPE_MAPPING:
                    relation_target = field_type
            
            fields.append(Field(
                name=field_name,
                type=field_type,
                is_optional=is_optional,
                is_list=is_list,
                default_value=default_value,
                is_id=is_id,
                is_unique=is_unique,
                is_updated_at=is_updated_at,
                relation_target=relation_target,
                relation_fields=relation_fields,
                relation_references=relation_references
            ))
        
        return fields
    
    def _parse_indices(self, model_body: str) -> List[str]:
        indices = []
        index_matches = re.findall(r'@@index\(\[([^\]]+)\]\)', model_body)
        for match in index_matches:
            indices.append(match)
        return indices
    
    def _parse_unique_constraints(self, model_body: str) -> List[List[str]]:
        constraints = []
        unique_matches = re.findall(r'@@unique\(\[([^\]]+)\]\)', model_body)
        for match in unique_matches:
            fields = [f.strip() for f in match.split(',')]
            constraints.append(fields)
        return constraints


class PythonGenerator:
    def __init__(self, models: List[Model]):
        self.models = models
        self.model_names = {model.name for model in models}
    
    def generate_sqlalchemy_models(self) -> str:
        output = []
        output.append('"""SQLAlchemy models generated from Prisma schema."""')
        output.append('from datetime import datetime')
        output.append('from sqlalchemy import Boolean, DateTime, Float, Integer, String, Text, ForeignKey, Index')
        output.append('from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship')
        output.append('from typing import Optional, List')
        output.append('')
        output.append('')
        output.append('class Base(DeclarativeBase):')
        output.append('    pass')
        output.append('')
        output.append('')
        
        for model in self.models:
            output.extend(self._generate_sqlalchemy_model(model))
            output.append('')
        
        return '\n'.join(output)
    
    def generate_pydantic_schemas(self) -> str:
        output = []
        output.append('"""Pydantic schemas generated from Prisma schema."""')
        output.append('from datetime import datetime')
        output.append('from pydantic import BaseModel, ConfigDict')
        output.append('from typing import Optional, List')
        output.append('')
        output.append('')
        
        for model in self.models:
            output.extend(self._generate_pydantic_schemas(model))
            output.append('')
        
        return '\n'.join(output)
    
    def _generate_sqlalchemy_model(self, model: Model) -> List[str]:
        lines = []
        lines.append(f'class {model.name}(Base):')
        lines.append(f'    __tablename__ = "{self._to_snake_case(model.name)}"')
        lines.append('')
        
        # Generate fields
        for field in model.fields:
            if field.relation_target and field.relation_target in self.model_names:
                # This is a relation field, handle it separately
                if field.is_list:
                    # One-to-many or many-to-many
                    lines.append(f'    {field.name}: Mapped[List["{field.relation_target}"]] = relationship()')
                else:
                    # One-to-one or many-to-one
                    lines.append(f'    {field.name}: Mapped[Optional["{field.relation_target}"]] = relationship()')
            else:
                # Regular field
                field_def = self._generate_sqlalchemy_field(field)
                lines.append(f'    {field_def}')
        
        # Generate indices
        if model.indices:
            lines.append('')
            for index_fields in model.indices:
                lines.append(f'    __table_args__ = (Index("idx_{model.name.lower()}_{index_fields}", {index_fields}),)')
        
        return lines
    
    def _generate_sqlalchemy_field(self, field: Field) -> str:
        # Map Prisma types to SQLAlchemy types
        parser = PrismaParser()
        
        if field.type in parser.SQLALCHEMY_TYPE_MAPPING:
            sa_type = parser.SQLALCHEMY_TYPE_MAPPING[field.type]
        else:
            sa_type = 'String'  # Default fallback
        
        # Build field definition
        field_parts = []
        
        # Type annotation
        if field.is_optional:
            type_annotation = f'Optional[{parser.TYPE_MAPPING.get(field.type, "str")}]'
        else:
            type_annotation = parser.TYPE_MAPPING.get(field.type, 'str')
        
        # SQLAlchemy column definition
        column_args = [sa_type]
        
        if field.is_id:
            column_args.append('primary_key=True')
        
        if field.is_unique:
            column_args.append('unique=True')
        
        if not field.is_optional and not field.is_id:
            column_args.append('nullable=False')
        
        # Handle foreign keys
        if field.relation_fields and field.name in field.relation_fields:
            target_table = self._to_snake_case(field.relation_target) if field.relation_target else 'unknown'
            target_field = field.relation_references[0] if field.relation_references else 'id'
            column_args.append(f'ForeignKey("{target_table}.{target_field}")')
        
        column_def = f'mapped_column({", ".join(column_args)})'
        
        return f'{field.name}: Mapped[{type_annotation}] = {column_def}'
    
    def _generate_pydantic_schemas(self, model: Model) -> List[str]:
        lines = []
        
        # Base schema
        lines.append(f'class {model.name}Base(BaseModel):')
        lines.append('    """Base schema with common fields."""')
        
        for field in model.fields:
            if not field.relation_target or field.relation_target not in self.model_names:
                field_def = self._generate_pydantic_field(field)
                lines.append(f'    {field_def}')
        
        lines.append('')
        lines.append('')
        
        # Create schema
        lines.append(f'class {model.name}Create({model.name}Base):')
        lines.append('    """Schema for creating new records."""')
        lines.append('    pass')
        lines.append('')
        lines.append('')
        
        # Response schema
        lines.append(f'class {model.name}Response({model.name}Base):')
        lines.append('    """Schema for API responses."""')
        lines.append('    model_config = ConfigDict(from_attributes=True)')
        lines.append('')
        
        # Add ID and timestamps that are typically auto-generated
        id_field = next((f for f in model.fields if f.is_id), None)
        if id_field:
            parser = PrismaParser()
            id_type = parser.TYPE_MAPPING.get(id_field.type, 'str')
            lines.append(f'    {id_field.name}: {id_type}')
        
        # Add created/updated timestamps
        for field in model.fields:
            if field.name in ['createdAt', 'updatedAt'] or field.is_updated_at:
                lines.append(f'    {field.name}: datetime')
        
        return lines
    
    def _generate_pydantic_field(self, field: Field) -> str:
        parser = PrismaParser()
        
        # Skip relation fields and auto-generated fields
        if (field.relation_target or 
            field.is_id or 
            field.name in ['createdAt', 'updatedAt'] or 
            field.is_updated_at):
            return None
        
        # Type annotation
        py_type = parser.TYPE_MAPPING.get(field.type, 'str')
        
        if field.is_list:
            py_type = f'List[{py_type}]'
        
        if field.is_optional:
            if field.default_value:
                return f'{field.name}: Optional[{py_type}] = {self._convert_default_value(field.default_value)}'
            else:
                return f'{field.name}: Optional[{py_type}] = None'
        else:
            return f'{field.name}: {py_type}'
    
    def _convert_default_value(self, default_value: str) -> str:
        """Convert Prisma default values to Python equivalents."""
        if default_value in ['true', 'false']:
            return default_value.title()
        elif default_value == 'now()':
            return 'datetime.now()'
        elif default_value == 'autoincrement()':
            return 'None'  # Will be handled by database
        elif default_value == 'cuid()':
            return 'None'  # Will be generated
        else:
            return default_value
    
    def _to_snake_case(self, name: str) -> str:
        """Convert PascalCase to snake_case."""
        s1 = re.sub('(.)([A-Z][a-z]+)', r'\1_\2', name)
        return re.sub('([a-z0-9])([A-Z])', r'\1_\2', s1).lower()


def main():
    if len(sys.argv) != 2:
        print("Usage: python prisma_to_python.py <prisma_schema_path>")
        sys.exit(1)
    
    schema_path = Path(sys.argv[1])
    if not schema_path.exists():
        print(f"Error: Schema file {schema_path} not found")
        sys.exit(1)
    
    # Parse schema
    schema_content = schema_path.read_text()
    parser = PrismaParser()
    models = parser.parse_schema(schema_content)
    
    # Generate Python code
    generator = PythonGenerator(models)
    
    # Output directory
    output_dir = schema_path.parent / "generated"
    output_dir.mkdir(exist_ok=True)
    
    # Generate SQLAlchemy models
    sqlalchemy_code = generator.generate_sqlalchemy_models()
    (output_dir / "models.py").write_text(sqlalchemy_code)
    
    # Generate Pydantic schemas
    pydantic_code = generator.generate_pydantic_schemas()
    (output_dir / "schemas.py").write_text(pydantic_code)
    
    print(f"Generated SQLAlchemy models: {output_dir}/models.py")
    print(f"Generated Pydantic schemas: {output_dir}/schemas.py")


if __name__ == "__main__":
    main()