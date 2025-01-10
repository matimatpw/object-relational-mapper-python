

from zprp_orm_group_1_2024z.models.Field import FieldInfo


def get_field_info_migration_string(field_name: str, field_info: FieldInfo) -> str:
    field_name_string: str = f'field_name="{field_name}"'
    annotation_string: str = f"annotation={field_info.annotation.__name__}" if field_info.annotation else None
    nullable_string: str = f"nullable={field_info.nullable}" if field_info.nullable else None
    primary_key_string: str = f"primary_key={field_info.primary_key}" if field_info.primary_key else None

    combined_field_info_string = ", ".join(s for s in [field_name_string, annotation_string, nullable_string, primary_key_string] if s is not None)
    return f"FieldInfo({combined_field_info_string})"