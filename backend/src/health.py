from common import response


def lambda_handler(event, context):
    return response(200, {"status": "ok"})
