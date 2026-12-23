from fastapi import FastAPI, UploadFile
from fastapi.responses import JSONResponse
from parse_lk import main, search_one_cad, search_cadastr_by_address
from nspd import NSPD

app = FastAPI()
nspd = NSPD()

@app.get('/getInfoForOneCad/{cad_num}')
async def get_info_for_one_cad(cad_num: str):
    result = await search_one_cad(cad_num)

    result_json = []
    for res in result:
        temp = dict()
        temp['uuid'] = res[0]
        temp['filename'] = res[1]
        temp['cadastral_number'] = res[2]
        temp['rr_info'] = res[3]
        result_json.append(temp)

    return JSONResponse({'content': result_json})

@app.get('/searchObjectCadastrByAddress/{address}')
async def search_object_cadastr_by_address(address: str):
    result = await search_cadastr_by_address(address)

    return JSONResponse(result)

@app.post("/file/")
async def upload_file(file: UploadFile):
    result = await main(file)

    await file.close()

    result_json = []
    for res in result:
        temp = dict()
        temp['uuid'] = res[0]
        temp['filename'] = res[1]
        temp['cadastral_number'] = res[2]
        temp['rr_info'] = res[3]
        result_json.append(temp)

    return JSONResponse({'content': result_json})

@app.get("/getInfoNspd/{cadastral}")
async def get_info_nspd(cadastral: str):
    response =await nspd.get_info(cadastral)

    return JSONResponse({'content': response})

@app.get("/getPomNspd/{object_id}")
async def get_info_nspd(object_id: str):
    response = await nspd.get_pom(object_id)

    return JSONResponse({'content': response})

# uvicorn API:app --host 0.0.0.0 --port 5000 --workers 4
