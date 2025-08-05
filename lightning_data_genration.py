
import asyncio
import websockets
import json
import nest_asyncio

# This allows running asyncio in a Colab notebook or other similar environments
nest_asyncio.apply()

# --- LZW DECODING FUNCTION (UNCHANGED) ---
def decode_blitzortung(encoded_str):
    """
    Decodes the LZW-obfuscated string from the Blitzortung WebSocket.
    """
    dictionary = {i: chr(i) for i in range(256)}
    next_code = 256

    if not encoded_str:
        return ""

    old_phrase = encoded_str[0]
    result = [old_phrase]

    for char_code in encoded_str[1:]:
        code = ord(char_code)

        if code < next_code:
            entry = dictionary[code]
        else:
            entry = old_phrase + old_phrase[0]

        result.append(entry)
        dictionary[next_code] = old_phrase + entry[0]
        next_code += 1
        old_phrase = entry

    return "".join(result)

async def receive_lightning_data():
    """
    Connects to the Blitzortung WebSocket, sends the correct subscription message,
    and prints the structured lightning strike data.
    """
    uri = "wss://ws1.blitzortung.org/"

    try:
        async with websockets.connect(uri) as websocket:
            print("Connected to Blitzortung WebSocket.")

            # Send the correct subscription message
            await websocket.send('{"a":111}')
            print("Subscription message sent. Waiting for data...")

            async for message in websocket:
                try:
                    # Decode the message and parse the JSON
                    deobfuscated_string = decode_blitzortung(message)
                    data = json.loads(deobfuscated_string)

                    # --- BEGIN STRUCTURED PRINTING ---
                    print("\n" + "="*50)
                    print("NEW LIGHTNING STRIKE DETECTED")
                    print("="*50)

                    # Print main strike details
                    print(f"Time:       {data.get('time')}")
                    print(f"Latitude:   {data.get('lat')}")
                    print(f"Longitude:  {data.get('lon')}")
                    print(f"Altitude:   {data.get('alt')}")
                    print(f"Delay:      {data.get('delay')}s")
                    print(f"Status:     {data.get('status')}")

                    # Print detector station information if available
                    if 'sig' in data and data['sig']:
                        print("\n--- DETECTING STATIONS ---")
                        for station in data['sig']:
                            print(f"Station ID: {station.get('sta')} | "
                                  f"Time: {station.get('time')} | "
                                  f"Lat: {station.get('lat')} | "
                                  f"Lon: {station.get('lon')} | "
                                  f"Status: {station.get('status')}")

                    print("="*50 + "\n")
                    # --- END STRUCTURED PRINTING ---

                except json.JSONDecodeError as e:
                    print(f"Error decoding JSON: {e}")
                    print(f"Raw decoded string: {deobfuscated_string}")
                except Exception as e:
                    print(f"An unexpected error occurred: {e}")

    except websockets.exceptions.ConnectionClosed as e:
        print(f"Connection closed: {e}")
    except Exception as e:
        print(f"An error occurred: {e}")

if __name__ == "__main__":
    try:
        asyncio.run(receive_lightning_data())
    except KeyboardInterrupt:
        print("Program terminated by user.")

