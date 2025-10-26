from databases import Database #type:ignore


DATABASE_URL="sqlite:///./todos.db"
database=Database(DATABASE_URL)

