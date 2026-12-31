def traduct_response_status(status):
    status_signification = {
        401 : "Unauthorized",
        403 : "Forbidden",
        404 : "Not Found",
        429 : "Too Many Request",
        500 : "Error servor",
        502 : "Error servor",
        503 : "Error servor",
        504 : "Error servor",
    }
    if status in status_signification:
        return status_signification[status]
    else:
        return f"Error with the code {status} is not know"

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