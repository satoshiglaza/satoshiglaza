"""Read-only client for the disposable TGT network."""
import http.client
import json

CHAIN = "tgt-local-synthetic-1"


def display(units):
    if type(units) is not int or units < 0:
        raise ValueError("expected nonnegative atomic units")
    return f"{units // 1000000}.{units % 1000000:06d}"


def _get(path):
    conn = http.client.HTTPConnection("127.0.0.1", 27657, timeout=4)
    try:
        conn.request("GET", path)
        response = conn.getresponse()
        if response.status != 200:
            raise RuntimeError("local RPC unavailable")
        obj = json.loads(response.read(4000000))
        if "error" in obj:
            raise RuntimeError("RPC rejected the query")
        return obj["result"]
    finally:
        conn.close()


def height():
    status = _get("/status")
    if status["node_info"]["network"] != CHAIN:
        raise RuntimeError("unexpected network")
    return int(status["sync_info"]["latest_block_height"])


def block(number):
    if type(number) is not int or number < 1:
        raise ValueError("height must be positive")
    result = _get(f"/block?height={number}")
    header = result["block"]["header"]
    if header["chain_id"] != CHAIN or int(header["height"]) != number:
        raise RuntimeError("unexpected block")
    return {"height": number, "time": header["time"],
            "hash": result["block_id"]["hash"],
            "transactions": len(result["block"]["data"]["txs"] or [])}


if __name__ == "__main__":
    print(block(height()))
