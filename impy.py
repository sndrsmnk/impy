#!/usr/bin/python3
import requests
import os
import sys
import json
from datetime import datetime
from random import choice
from string import ascii_lowercase

API_KEY = 'xyz'
BASE_URL = 'https://localhost'
ALBUM_NAME = 'Picture Pastes'

headers = {
    'Accept': 'application/json',
    'X-API-Key': API_KEY
}

album_id = False
response = requests.get(f'{BASE_URL}/api/albums', headers=headers)
albums = response.json()
for album in albums:
    if album['albumName'] == ALBUM_NAME:
        album_id = album['id']
        break
if not album_id:
    print(f'Album "{ALBUM_NAME}" not found.')
    sys.exit(1)

file = sys.argv[1]
try:
    stats = os.stat(file)
except FileNotFoundError:
    print(f'File "{file}" not found.')
    sys.exit(1)

data = {
    'deviceAssetId': f'{file}-{stats.st_mtime}',
    'deviceId': 'python',
    'fileCreatedAt': datetime.fromtimestamp(stats.st_mtime),
    'fileModifiedAt': datetime.fromtimestamp(stats.st_mtime),
    'isFavorite': 'false',
}
files = {'assetData': open(file, 'rb')}
response = requests.post(f'{BASE_URL}/api/assets', headers=headers, data=data, files=files)
asset = response.json()
asset_id = asset['id']

data = {'ids': [asset_id]}
response = requests.put(f'{BASE_URL}/api/albums/{album_id}/assets', headers=headers, json=data)
album_add = response.json()
if 'success' not in album_add[0] or album_add[0]['success'] != True:
    print('Asset add to album failed.')
    print(response.text)
    sys.exit(1)

slug = "".join(choice(ascii_lowercase) for i in range(10))
data = {
    "allowDownload": True,
    "allowUpload": False,
    "showMetadata": False,
    "assetIds": [asset_id],
    "description": file,
    "slug": slug,
    "type": 'INDIVIDUAL'
}
response = requests.post(f'{BASE_URL}/api/shared-links', headers=headers, json=data)
shared_info = response.json()
print(f'{BASE_URL}/s/{slug}')
