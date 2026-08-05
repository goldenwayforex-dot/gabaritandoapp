# bancos/__init__.py
# Este pacote guarda cada prova/trilha como um arquivo Python separado.
# Para adicionar uma nova prova (OAB, INSS, PF, etc.), basta criar um novo
# arquivo aqui seguindo o mesmo padrão de enem_2025_azul.py:
#
#   INFO = {"titulo": "...", "categoria": "...", "descricao": "...", "ano": ...}
#   QUESTOES = [ {"id":.., "area":.., "enunciado":.., "opcoes":{...}, "gabarito":".."}, ... ]
#
# O loader.py detecta o arquivo automaticamente, sem precisar mexer no app.py.
