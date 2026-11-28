import configparser
import os

import oracledb


def connectionBD():
    """Conexión a Oracle. Usuario y clave se leen de variables de entorno
    (DB_USER / DB_PASSWORD); database.properties solo guarda datos no sensibles."""
    config = configparser.ConfigParser()
    config.read('database.properties')
    port = config.get('Database', 'puerto')
    service_Name = config.get('Database', 'service_name')
    hostname = config.get('Database', 'hostname')
    username = os.environ.get('DB_USER') or config.get('Database', 'name_username', fallback='')
    password = os.environ.get('DB_PASSWORD', '')
    if not username or not password:
        raise AssertionError("Defina las variables de entorno DB_USER y DB_PASSWORD para conectarse a la BD")

    try:
        cliente = os.environ.get('ORACLE_CLIENT_DIR')
        if cliente:  # modo thick solo si se indica la ruta del Instant Client
            oracledb.init_oracle_client(lib_dir=cliente)
        dsn_tns = oracledb.makedsn(hostname, port, service_name=service_Name)
        connection = oracledb.connect(user=username, password=password, dsn=dsn_tns, disable_oob=True)
        print("[LOG] Se ejecutó correctamente la conexión a la BD")
        return connection
    except oracledb.DatabaseError as e:
        # Antes: se capturaba cx_Oracle.DatabaseError (módulo no importado) -> NameError
        # y se devolvía None, ocultando el error real.
        raise AssertionError(f"No se pudo conectar a la BD: {e}") from e


def consultaCliente(id_Cliente, connection):
    cursor = connection.cursor()
    try:
        query = ("SELECT C.C0902 AS COD_CLIENTE_BD, C.C1040 AS COD_TIPO_CLIENTE, C.C1000 AS NOMBRE_RSOCIAL, "
                 "C.C1023 AS FECHA_CREACION, P.C1431 AS TIPO_DOC, P.C1432 AS NRO_DOCUMENTO, P.C1437 AS TIPO_CLIENTE "
                 "FROM edyficar.CL_CLIENTES C LEFT JOIN edyficar.cl_clientpersona P ON P.C1430 = C.C0902 "
                 "WHERE C.C0902 = :id_cliente")
        cursor.execute(query, id_cliente=id_Cliente)
        return cursor.fetchone()
    finally:
        cursor.close()


def consultaHBIdentity(doc_cliente, connection):
    cursor = connection.cursor()
    try:
        # Variable enlazada (:doc) en lugar de f-string: evita inyección SQL
        query = """
                select y.id, y.documentnumber, y.documenttype, y.clientid, y.status, y.type,
                y.typelock, y.appversion, y.channel
                from edyficar.hb_identity y
                where y.documentnumber = :doc
                """
        cursor.execute(query, doc=doc_cliente)
        columns = [col[0] for col in cursor.description]
        rows = [dict(zip(columns, row)) for row in cursor]
        return rows, columns
    finally:
        cursor.close()
