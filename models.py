from sqlalchemy import Table,Column,Integer,String,Boolean,MetaData # pyright: ignore[reportMissingImports]

metadata=MetaData()

todos=Table(
    "todos",
    metadata,
    Column("id",Integer,primary_key=True),
    Column("task",String,nullable=False),
    Column("completed",Boolean,default=False)

)