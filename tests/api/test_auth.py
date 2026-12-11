import re

from conduit.api import ConduitApi
from conduit.data import new_user

JWT = re.compile(r"^[\w-]+\.[\w-]+\.[\w-]+$")  # header.payload.assinatura em base64url


def test_cadastro_e_login_retornam_token_jwt(api_context):
    anonymous = ConduitApi(api_context)
    user = new_user()

    register = anonymous.register(user)
    assert register.status == 201

    login = anonymous.login(user["email"], user["password"])
    assert login.status == 200
    assert JWT.match(login.json()["user"]["token"])


def test_login_com_senha_invalida_e_rejeitado(api_context, user):
    response = ConduitApi(api_context).login(user["email"], "senha-errada")

    # o enunciado aceita 401 ou 403; o teste fixa o que a API faz, para detectar mudança
    assert response.status == 403
