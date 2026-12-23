import asyncio
import json
import random
import time
from datetime import datetime

import cv2
import httpx
import numpy as np
import pandas as pd
import tensorflow as tf
import logging
import uuid

from decorator import decorator
from fake_useragent import UserAgent
from tqdm.asyncio import tqdm_asyncio
from silence_tensorflow import silence_tensorflow

from tensorflow import keras
from tensorflow.keras import layers


silence_tensorflow()
logging.basicConfig(filename='app.log', level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)
characters = ['1', '2', '3', '4', '5', '6', '7', '8', '9', 'а', 'б', 'в', 'г', 'д', 'е', 'и', 'к', 'л', 'м', 'н', 'п', 'р', 'с', 'т', 'у', 'ф', 'х', 'ч', 'э', 'я']
char_to_num = layers.StringLookup(
        vocabulary=list(characters), mask_token=None
    )
num_to_char = layers.StringLookup(
    vocabulary=char_to_num.get_vocabulary(), mask_token=None, invert=True
)

session = httpx.Client(verify=False)

model = keras.models.load_model('models/pred.keras')

browsers = ["chrome", "firefox"],
os_list = ["windows", "macos", "linux", "android", "ios"],
platforms = ["pc", "mobile", "tablet"]


def retry_on_exception(exceptions, tries: int = 5, delay: float = 5):
    @decorator
    async def wrapper(func, *args, **kwargs):
        for current_tries in range(tries):
            try:
                return await func(*args, **kwargs)
            except exceptions as e:
                if current_tries + 1 == tries:
                    print(e)
                    return str(uuid.uuid4()), 'ошибка получения информации из росреестра'

                logger.info(f'Task retrying in {delay} seconds, func: {func.__name__}')

                await asyncio.sleep(delay)

    return wrapper


async def decode_batch_predictions(pred):
    input_len = np.ones(pred.shape[0]) * pred.shape[1]
    # Use greedy search. For complex tasks, you can use beam search
    results = keras.backend.ctc_decode(pred, input_length=input_len, greedy=True)[0][0][
        :, :5
    ]
    # Iterate over the results and get back the text
    output_text = []
    for res in results:
        res = tf.strings.reduce_join(num_to_char(res)).numpy().decode("utf-8")
        output_text.append(res)
    logger.info(f'Decode: {output_text}')
    return output_text


def encode_single_sample(img_path, label):
    # 1. Read image
    img = tf.io.read_file(img_path)
    # 2. Decode and convert to grayscale
    img = tf.io.decode_png(img, channels=1)
    # 3. Convert to float32 in [0, 1] range
    img = tf.image.convert_image_dtype(img, tf.float32)
    # 5. Transpose the image because we want the time
    # dimension to correspond to the width of the image.
    img = tf.transpose(img, perm=[1, 0, 2])
    # 6. Map the characters in label to numbers
    # label = char_to_num(tf.strings.unicode_split(label, input_encoding="UTF-8"))
    # 7. Return a dict as our model is expecting two inputs
    logger.info(f'Encode: "label": {label}')
    return {"image": img, "label": label}

@retry_on_exception(exceptions=Exception, delay=10)
async def captcha_solve(headers):

    try:
        captcha = session.get("https://lk.rosreestr.ru/account-back/captcha.png", headers=headers)
        time.sleep(0.5)
    except Exception as e:
        logger.error(f'Error get captcha: {e}')
        raise Exception

    with open("captcha.png", "wb") as file:
        file.write(captcha.content)

    validation_dataset = tf.data.Dataset.from_tensor_slices((["captcha.png"], ["test"]))

    validation_dataset = (
        validation_dataset.map(
            encode_single_sample, num_parallel_calls=tf.data.AUTOTUNE
        )
        .batch(1)
        .prefetch(buffer_size=tf.data.AUTOTUNE)
    )

    for batch in validation_dataset.take(1):
        batch_images = batch["image"]
        batch_labels = batch["label"]

        preds = model.predict(batch_images, verbose=0)
        pred_texts = await decode_batch_predictions(preds)

    captcha = pred_texts[0]
    logger.info(f'captcha: {captcha}')

    return captcha

async def work(cad_num):
    id = uuid.uuid4()

    HEADERS = {
        'User-Agent': UserAgent(
            browsers=random.choice(browsers),
            os=random.choice(os_list),
            platforms=random.choice(platforms)
        ).random
    }

    captcha = await captcha_solve(HEADERS)

    cad_part = cad_num.split(":")
    last_part = cad_part[-1]
    for i in cad_part[-1]:
        if i == '0' and len(cad_part[0]) > 2:
            last_part = last_part[1:]
        else:
            break

    cad_num = cad_num.replace(cad_part[-1], last_part)

    payloads = {
        "cadNumbers": [cad_num],
        "captcha": captcha,
        "filterType": 'cadastral'
    }

    url_pattern_query = f"https://lk.rosreestr.ru/account-back/on"

    try:
        get_info = session.post(url_pattern_query, json=payloads, headers=HEADERS)
        time.sleep(1)
    except Exception as e:
        logger.error(f'Error get info: {e}')
        raise Exception

    content = bytes.decode(get_info.content, encoding='utf-8')
    if "Wrong captcha" in content or "Произошла ошибка получения" in content:
        logger.info('Retry run function work: WRONG CAPTCHA or many connect!!!')
        raise Exception

    return str(id), content


async def get_info(response_data):
    info = {"elements": []}
    try:
        data = json.loads(response_data)
    except Exception as e:
        logger.error(e , response_data)
        return None
    if len(data["elements"]) > 0:
        if data["elements"][0]["rights"]:
            for rights in data["elements"][0]["rights"]:
                temp = {}
                temp["cadNumber"] = data["elements"][0]["cadNumber"]
                temp["objType"] = data["elements"][0]["objType"]
                temp["assignationCode"] = data["elements"][0]["purpose"]
                temp["area"] = data["elements"][0]["area"]
                temp["readableAddress"] = data["elements"][0]["address"]["readableAddress"]
                regDate = datetime.fromtimestamp(int(data["elements"][0]["regDate"]) / 1000).strftime("%Y-%m-%d")
                temp["regDate"] = regDate
                temp["rightType"] = rights["rightType"]
                rightRegDate = datetime.fromtimestamp(int(rights["rightRegDate"]) / 1000).strftime(
                    "%Y-%m-%d")
                temp["rightRegDate"] = rightRegDate
                temp["rightNumber"] = rights["rightNumber"]
                temp["part"] = rights["part"]
                temp["ownershipType"] = rights["ownershipType"]
                temp["rightTypeDesc"] = rights["rightTypeDesc"]
                temp["sharedOwnershipType"] = rights["sharedOwnershipType"]
                infoUpdateDate = datetime.fromtimestamp(int(data["elements"][0]["infoUpdateDate"]) / 1000).strftime(
                    "%Y-%m-%d")
                temp["infoUpdateDate"] = infoUpdateDate
                temp["floor"] = data["elements"][0]["floor"]
                temp["oksYearBuild"] = data["elements"][0]["oksYearBuild"]
                temp["status"] = data["elements"][0]["status"]
                if data["elements"][0]["cancelDate"]:
                    cancelDate = datetime.fromtimestamp(int(data["elements"][0]["cancelDate"]) / 1000).strftime("%Y-%m-%d")
                    temp["cancelDate"] = cancelDate
                else:
                    temp["cancelDate"] = None
                temp["responseJson"] = response_data
                info["elements"].append(temp)
        else:
            temp = {}
            temp["cadNumber"] = data["elements"][0]["cadNumber"]
            temp["objType"] = data["elements"][0]["objType"]
            temp["assignationCode"] = data["elements"][0]["purpose"]
            temp["area"] = data["elements"][0]["area"]
            temp["readableAddress"] = data["elements"][0]["address"]["readableAddress"]
            regDate = datetime.fromtimestamp(int(data["elements"][0]["regDate"]) / 1000).strftime("%Y-%m-%d")
            temp["regDate"] = regDate
            temp["rightType"] = None
            temp["rightRegDate"] = None
            temp["rightNumber"] = None
            temp["part"] = None
            temp["ownershipType"] = None
            temp["rightTypeDesc"] = None
            temp["sharedOwnershipType"] = None
            infoUpdateDate = datetime.fromtimestamp(int(data["elements"][0]["infoUpdateDate"]) / 1000).strftime(
                "%Y-%m-%d")
            temp["infoUpdateDate"] = infoUpdateDate
            temp["floor"] = data["elements"][0]["floor"]
            temp["oksYearBuild"] = data["elements"][0]["oksYearBuild"]
            temp["status"] = data["elements"][0]["status"]
            if data["elements"][0]["cancelDate"]:
                cancelDate = datetime.fromtimestamp(int(data["elements"][0]["cancelDate"]) / 1000).strftime("%Y-%m-%d")
                temp["cancelDate"] = cancelDate
            else:
                temp["cancelDate"] = None
            temp["responseJson"] = response_data
            info["elements"].append(temp)
    else:
        return None
    return info


async def search_one_cad(cad_num):
    data_batch = []
    uuid_id, content = await work(cad_num)
    content = await get_info(content)
    data_batch.append((uuid_id, None, cad_num, content))
    return data_batch


async def main(file_cuba):
    df = pd.read_csv(file_cuba.file, sep=';')
    data_batch = []
    async for cad in tqdm_asyncio(df['cadastral_number']):
        uuid_id, content = await work(cad)
        content = await get_info(content)
        data_batch.append((uuid_id, file_cuba.filename, cad, content))
    return data_batch

async def search_cadastr_by_address(address):
    HEADERS = {
        'User-Agent': UserAgent(
            browsers=random.choice(browsers),
            os=random.choice(os_list),
            platforms=random.choice(platforms)
        ).random
    }

    url_pattern_query = f"https://lk.rosreestr.ru/account-back/address/search?term={address}&objType=all"

    try:
        get_info = session.get(url_pattern_query, headers=HEADERS)

        content = bytes.decode(get_info.content, encoding='utf-8')
        logger.info(f'{content}')
        response = json.loads(content)
    except json.JSONDecodeError as e:
        logger.error(f'Error json loads: {e}')
        raise Exception
    except Exception as e:
        logger.error(f'Error get info: {e} for address {address}')
        raise Exception

    return response