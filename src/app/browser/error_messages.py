from http import HTTPStatus

def translate_response_status(status):
    return HTTPStatus(status).phrase

def traduct_global_page_error(msg):
    if "ERR_NAME_NOT_RESOLVED" in msg:
        return "Not existing domain"
    elif "ERR_CONNECTION_REFUSED" in msg:
        return "Connexion refused"
    elif "ERR_CERT_" in msg:
        return "Error ssl certificate"
    elif "invalid URL" in msg:
        return "Invalid Url"
    return f"Error : {msg}"