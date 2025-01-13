from zprp_orm_group_1_2024z.models.Field import FieldInfo


def get_field_info_migration_string(field_name: str, field_info: FieldInfo) -> str:
    field_name_string: str = f'field_name="{field_name}"'
    annotation_string: str = (
        f"annotation={field_info.annotation.__name__}"
        if field_info.annotation
        else None
    )
    nullable_string: str = (
        f"nullable={field_info.nullable}" if field_info.nullable is not None else None
    )
    primary_key_string: str = (
        f"primary_key={field_info.primary_key}"
        if field_info.primary_key is not None
        else None
    )

    foreign_key_string: str = (
        f'foreign_key="{field_info.foreign_key}"'
        if field_info.foreign_key is not None
        else None
    )
    ondelete_string: str = (
        f'ondelete="{field_info.ondelete}"' if field_info.ondelete else None
    )
    unique_string: str = (
        f"unique={field_info.unique}" if field_info.unique is not None else None
    )

    all_properties: list[str] = [
        field_name_string,
        annotation_string,
        nullable_string,
        primary_key_string,
        foreign_key_string,
        ondelete_string,
        unique_string,
    ]

    combined_field_info_string = ", ".join(s for s in all_properties if s is not None)
    return f"FieldInfo({combined_field_info_string})"
