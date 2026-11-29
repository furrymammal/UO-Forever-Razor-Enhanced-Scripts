
# Made by MeesaJarJar - http://github.com/MeesaJarJar/  --------#
# BabyBro / MeesaJarJar on Discord - Peace & Love! -------------#
# -VER 1.0 -----------------------------------------------------#
# Description: Vendor Scanner - MeesaJarJar.shop edition.
# Site: https://MeesaJarJar.shop/
# I have placed a simple frontend and an endpoint for pushing
# images and data for vendor listings and items for sale on
# UOForever since so many people msged me about it.
#
# This script is the vendor scanning portion of the operation.
# All you need is a spellbook with blade spirits (We use this to
# stop our player from moving when it detects a vendor it has not
# scanned yet, so that you stay in place.) Start the script and
# then run around yew or whatever vendors you want to scan.
# The script will tell you STOP MOVING when it detects a vendor.
# When its done, it tells you to KEEP MOVING.
#
# This way we can all update, and share together as a server <3
# WARNING --- THIS WILL HAVE ERRORS - JUST IGNORE THEM lol
# -------------------------------------------------------------#
# START CONFIG ------------------------------------------------#

# The output folder determines where we write the images before sending them to the server
# We have to have a local copy to send it first, so it saves to this folder
output_folder = r"C:\Program Files (x86)\UOForever\UO\Forever\RazorEnhanced\Scripts\UOItems"

# END CONFIG --------------------------------------------------#

import urllib.request
import urllib.error
import mimetypes
import os
import re
import threading
import contextlib
import json
import random
from concurrent.futures import ThreadPoolExecutor
import time
from System.Collections.Generic import List
from System import Byte
import clr
clr.AddReference("System.Drawing")
from System.Drawing import Image
from System.Drawing.Imaging import ImageFormat
from contextlib import closing
# === CONFIG ===
MAX_THREADS = 8
delay = 10
upload_executor = ThreadPoolExecutor(max_workers=MAX_THREADS)
data_upload_executor = ThreadPoolExecutor(max_workers=2)
vendorMasterList = []
scannedContainers = set()
uploaded_images = set()
itemMasterList = []
#
domain = 'https://meesajarjar.shop/'

def save_item_image(image, filename):
    try:
        image.Save(filename, ImageFormat.Png)
        return True
    except Exception as e:
        print(f"Error saving image {filename}: {e}")
        return False

def remove_html_tags(input_string):
    pattern = r'<[^>]+>'
    return re.sub(pattern, '', input_string)

def remove_property_objects(s):
    pattern = r'<RazorEnhanced\.Property object at 0x[0-9a-fA-F]+'
    cleaned_string = re.sub(pattern, '', s)
    properties = re.findall(r'\[.*?\]', cleaned_string)
    properties_str = ','.join(properties)
    trailing_matches = re.findall(r'\)\|.*', cleaned_string)
    trailing_characters = trailing_matches[0][1:] if trailing_matches else ''
    final_string = properties_str + trailing_characters
    return remove_html_tags(final_string).replace('[Property],[ ', '')

def safe_urlopen(req, timeout=5):
    """Safely open a URL with automatic SSL cleanup."""
    try:
        response = urllib.request.urlopen(req, timeout=timeout)
        return response  # Just return the response directly
    except Exception:
        return None

def safe_close_response(response):
    """Safely close a response object."""
    try:
        if response:
            response.close()
            # Force socket cleanup
            if hasattr(response, 'fp') and response.fp:
                response.fp.close()
    except Exception:
        pass
uploaded_images_lock = threading.Lock()

def upload_image(file_name, file_data):
    """Upload image to server."""
    url = "https://meesajarjar.shop/imgUpload.php"
    response = None
    try:
        boundary = "----WebKitFormBoundary" + "".join(random.choice("0123456789ABCDEF") for _ in range(16))
        body = (
            f"--{boundary}\r\n"
            f'Content-Disposition: form-data; name="fileToUpload"; filename="{file_name}"\r\n'
            f"Content-Type: {mimetypes.guess_type(file_name)[0] or 'application/octet-stream'}\r\n\r\n"
        ).encode("utf-8") + file_data + f"\r\n--{boundary}--\r\n".encode("utf-8")

        headers = {
            "Content-Type": f"multipart/form-data; boundary={boundary}",
            "Content-Length": str(len(body)),
            "User-Agent": "PythonUploader/1.0",
        }
        req = urllib.request.Request(url, data=body, headers=headers, method="POST")
        response = safe_urlopen(req, timeout=15)
        if not response:
            print(f"Upload failed for {file_name}: no response")
            return
        response_text = response.read().decode("utf-8")

        try:
            response_data = json.loads(response_text)
            #print(f"Image Upload - Status: {response_data.get('status')} - {response_data.get('message')}")
        except Exception:
            print(f"Image Upload Response: {response_text}")
    except Exception as e:
        print(f"Error uploading image {file_name}: {e}")
    finally:
        if response:
            safe_close_response(response)

def check_and_upload_image(file_name, file_data):

    with uploaded_images_lock:
        if file_name in uploaded_images:
            return
        uploaded_images.add(file_name)

    Misc.Pause(random.randint(10, 100))

    response = None
    try:
        url = f"{domain}UOItems/{file_name}"
        req = urllib.request.Request(url, method="HEAD")
        response = safe_urlopen(req, timeout=5)
        if response and response.status == 200:
            return
    except Exception:
        pass
    finally:
        safe_close_response(response)

    upload_image(file_name, file_data)


def upload_image_in_background(image_path):
    file_name = os.path.basename(image_path)
    try:
        with open(image_path, "rb") as f:
            file_data = bytearray(f.read())
        upload_executor.submit(check_and_upload_image, file_name, bytes(file_data))
    except Exception as e:
        print(f"Error reading image file {image_path}: {e}")

def upload_data_worker(towrite_list):
    response = None
    try:
        url = "https://meesajarjar.shop/submit_item.php"
        data = json.dumps(towrite_list).encode('utf-8')
        headers = {'Content-Type': 'application/json', 'Content-Length': str(len(data))}
        req = urllib.request.Request(url, data=data, headers=headers, method="POST")

        response = safe_urlopen(req, timeout=10)
        if not response:
            print("Data upload failed: no response")
            return
        result = response.read().decode('utf-8')
        try:
            response_data = json.loads(result)
        except Exception:
            print("Item Data Upload ERROR")
            safe_result = (result[:500] + "\n...\n" + result[-500:]) if len(result) > 50 else result
            print(f"Item Data Upload Response: {safe_result}")
    except Exception as e:
        print("Error uploading data:", e)
    finally:
        safe_close_response(response)

def upload_data(towrite_list):
    data_upload_executor.submit(upload_data_worker, towrite_list)

def scan_container(container_serial, vendor_position, vendor_name):
    container = Items.FindBySerial(container_serial)
    if container and container.Serial not in scannedContainers:
        scannedContainers.add(container.Serial)
        if '0 items' not in str(container.Properties).lower():
            Misc.Pause(650)
            Items.UseItem(container)
            for item in container.Contains:
                if item.IsContainer:
                    scan_container(item.Serial, vendor_position, vendor_name)
                else:
                    itemMasterList.append([item.Serial, vendor_position[0], vendor_position[1], vendor_name.replace(',', '')])

def GetBackpackItemCountProperty(backpackSerial):
    props = Items.GetPropStringList(backpackSerial)
    for prop in props:
        if "items" in prop:
            match = re.search(r'(\d+) items', prop)
            if match:
                return int(match.group(1))
    return 0

def checkMoving():
    PlayerLastX = Misc.ReadSharedValue('PlayerLastX')
    PlayerLastY = Misc.ReadSharedValue('PlayerLastY')

    if PlayerLastX != Player.Position.X or PlayerLastY != Player.Position.Y:
        Misc.SetSharedValue('PlayerIsMoving', True)
    else:
        Misc.SetSharedValue('PlayerIsMoving', False)

    Misc.SetSharedValue('PlayerLastX', Player.Position.X)
    Misc.SetSharedValue('PlayerLastY', Player.Position.Y)


Journal.Clear()
Misc.ClearIgnore()
Misc.SetSharedValue('PlayerLastX', Player.Position.X)
Misc.SetSharedValue('PlayerLastY', Player.Position.Y)

towrite_list = []
while True:

    mobileFilter = Mobiles.Filter()
    mobileFilter.Enabled = True
    mobileFilter.RangeMin = -1
    mobileFilter.RangeMax = 16
    mobileFilter.CheckLineOfSight = False
    mobileFilter.IsGhost = False
    mobileFilter.Notorieties = List[Byte](bytes([7]))
    mobileFilter.CheckIgnoreObject = True
    foundMobiles = Mobiles.ApplyFilter(mobileFilter)

    checkMoving()
    Misc.Pause(500)
    count = 0
    if foundMobiles:


        for mobile in foundMobiles:
            if 'The Butler' not in str(mobile.Properties):

                while Misc.ReadSharedValue('PlayerIsMoving'):
                    Spells.Cast("Blade Spirits")
                    Timer.Create("BSTime",5000)
                    Player.HeadMessage(99, 'STOP MOVING!')
                    Misc.Pause(333)
                    checkMoving()
                count += 1
                if Journal.Search('wait to perform another'):
                    Journal.Clear()
                    delay += 25

               
                safe_name = re.sub(r'[^\w\s\-.,]', '', mobile.Name)
                Player.HeadMessage(0, f"Scraping Mob [{count}|{len(foundMobiles)}] : {safe_name}")
                if mobile.Serial not in vendorMasterList:
                    vendorMasterList.append(mobile.Serial)
                    vendorMobile = Mobiles.FindBySerial(mobile.Serial)
                    if vendorMobile is not None:
                        Misc.Pause(100)
                        Misc.WaitForContext(vendorMobile.Serial, 500)
                        Misc.ContextReply(vendorMobile, 0)
                        Misc.Pause(100)
                        Misc.IgnoreObject(vendorMobile)

                        if vendorMobile.Backpack is not None:
                            mymobilepack = vendorMobile.Backpack.Serial
                            cont = Items.FindBySerial(mymobilepack)
                            currentItemCount = GetBackpackItemCountProperty(mymobilepack)
                            if cont.Serial not in scannedContainers and currentItemCount > 0:
                                Misc.Pause(175)
                                Items.WaitForProps(cont, 1000)
                                currentItemCount = GetBackpackItemCountProperty(cont)
                                if currentItemCount > 0:
                                    Misc.Pause(175)
                                    Items.WaitForContents(cont, 250)
                                    for item in cont.Contains:
                                        Items.WaitForProps(item, 1000)
                                        if item.IsContainer and '0 items' not in str(item.Properties).lower() or 'Contents' in str(item.Properties) and '0 items' not in str(item.Properties).lower():
                                            scan_container(item.Serial, [vendorMobile.Position.X, vendorMobile.Position.Y], vendorMobile.Name)
                                        else:
                                            itemMasterList.append([item.Serial, vendorMobile.Position.X, vendorMobile.Position.Y, vendorMobile.Name.replace(',', '')])
    for item in itemMasterList:
        itemx = Items.FindBySerial(item[0])
        if itemx is not None:
            serial = str(item[0]).strip()
            item_id = str(itemx.ItemID).strip()
            name = remove_html_tags(str(itemx.Name)).strip()
            props = remove_property_objects(str(itemx.Properties)).strip()
            x = str(item[1]).strip()
            y = str(item[2]).strip()
            vendor = str(item[3]).strip()
            hue = str(itemx.Hue).strip()

            towrite = "|".join([serial, item_id, name, props, x, y, vendor, hue])

            if 'Price' in towrite and 'Not for sale' not in towrite:
                try:
                    itemImage = Items.GetImage(itemx.ItemID, itemx.Hue)
                    if itemImage:

                        if not os.path.exists(output_folder):
                            os.makedirs(output_folder)
                        output_filename = os.path.join(output_folder, f"{item_id}_{hue}.png")
                        if save_item_image(itemImage, output_filename):
                            Misc.Pause(5)
                            upload_image_in_background(output_filename)
                    else:
                        print(f"Image for item ID {itemx.ItemID} with hue {itemx.Hue} could not be generated.")
                except Exception as image_error:
                    print(f"Error generating image for item ID {itemx.ItemID} with hue {itemx.Hue}: {image_error}")

                towrite = ' '.join(towrite.split())
                towrite_list.append([serial, item_id, name, props, x, y, vendor, hue])

    if towrite_list:
        upload_data(list(towrite_list))
        towrite_list.clear()
        itemMasterList.clear()
    else:
        if Timer.Remaining("BSTime") >0:
            Spells.Interrupt()
        Player.HeadMessage(256, 'Keep Walking!')


            