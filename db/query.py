

# async def execute_insert_query(connection, data_batch):
#     query = f"INSERT INTO object_info (uuid, cadastral_number, rr_info) VALUES ($1, $2, $3, $4)"
#     await connection.executemany(query, data_batch)


async def execute_insert_query(connection, data_batch):
    query = f"INSERT INTO object_info_fast_api (uuid, filename, cadastral_number, rr_info) VALUES ($1, $2, $3, $4)"
    await connection.executemany(query, data_batch)


async def execute_result_from_filename(connection, filename):
    query = f"SELECT * FROM object_info_fast_api WHERE filename='{filename}'"
    content = await connection.fetch(query)
    return content


async def execute_get_info_for_cad(connection, cad):
    query = f"SELECT * FROM object_info_fast_api WHERE cadastral_number='{cad}'"
    content = await connection.fetch(query)
    return content


async def execute_get_info_for_uuid(connection, uuid_id):
    query = f"SELECT * FROM object_info_fast_api WHERE uuid='{uuid_id}'"
    content = await connection.fetch(query)
    return content


async def execute_update_query(connection, uuid_id, rr_info):
    query = f"UPDATE object_info_fast_api SET rr_info='{rr_info}' WHERE uuid='{uuid_id}'"
    await connection.execute(query)

# добавить запись логов в бд
# async def insert_logging(connection, log):
#     query = f"INSERT INTO logging VALUES ('%s', '%s', '%s')"
#     async with connection.cursor() as cursor:
#         await cursor.executemany(query, log)
#     await connection.commit()
