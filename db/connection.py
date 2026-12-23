import asyncpg
import settings


async def connect_to_database():
    connection = await asyncpg.connect(
        user=settings.username,
        password=settings.password,
        database=settings.database,
        host=settings.host,
        port=settings.port
    )

    # await connection.execute('''
    #     CREATE TABLE IF NOT EXISTS object_info_fast_api(
    #       	  uuid text PRIMARY KEY,
    #       	  filename text,
    #       	  cadastral_number text,
    #       	  rr_info text
    #       )
    # ''')

    return connection
