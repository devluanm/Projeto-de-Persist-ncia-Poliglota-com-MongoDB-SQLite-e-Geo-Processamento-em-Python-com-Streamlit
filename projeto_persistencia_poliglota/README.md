
# Projeto: Persistência Poliglota (SQLite + MongoDB) + Geo-Processamento em Python/Streamlit

## Objetivo
Desenvolver uma aplicação prática utilizando Persistência Poliglota (SQLite + MongoDB) para armazenar e consultar dados em diferentes contextos e implementar recursos de geoprocessamento utilizando JSON para manipular e visualizar dados espaciais (latitude/longitude).

## Arquitetura adotada
- **SQLite**: armazena tabelas relacionais como cidades/estados/países. Ideal para consultas SQL, joins e dados tabulares estruturados.
- **MongoDB**: armazena documentos JSON com coordenadas e metadados de pontos de interesse (POIs). Ideal para documentos sem esquema fixo, histórico e anotações de usuários.
- **Streamlit**: interface web interativa para cadastro, consulta e visualização em mapa (Folium via streamlit-folium).
- **Geoprocessamento**: funções em `geoprocessamento.py` que calculam distâncias (Haversine) e filtram pontos por proximidade.

## Estrutura do projeto
```
projeto_persistencia_poliglota/
│── app.py
│── db_sqlite.py
│── db_mongo.py
│── geoprocessamento.py
│── requirements.txt
│── data/                  # criado em tempo de execução (local.db)
```

## Exemplos de consultas realizadas
1. **Inserir cidade (SQLite)**  
```python
sql = SQLiteDB("data/local.db")
sql.insert_city("João Pessoa", "Paraíba", "Brasil")
```

2. **Inserir ponto (MongoDB)**  
```python
mongo = MongoDB("mongodb://localhost:27017/", "geo_project")
mongo.insert_point({
  "nome_local": "Praça da Independência",
  "cidade": "João Pessoa",
  "coordenadas": {"latitude": -7.11532, "longitude": -34.861},
  "descricao": "Ponto turístico central da cidade."
})
```

3. **Buscar pontos próximos de uma coordenada**  
```python
from geoprocessamento import nearby_points
origin = [-7.11532, -34.861]
points = mongo.list_points()
near = nearby_points(origin, points, radius_km=10.0)
```

## Como rodar
1. Criar virtualenv e instalar dependências
```bash
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```
2. Iniciar um MongoDB local (ex.: `mongod --dbpath /data/db`) ou usar MongoDB Atlas e ajustar URI em `db_mongo.py` ou na variável de inicialização do `MongoDB` no `app.py`.
3. Rodar Streamlit
```bash
streamlit run app.py
```

## Observações / Limitações
- O exemplo usa PyMongo conectado a `mongodb://localhost:27017/` por padrão. Ajuste conforme sua infraestrutura.
- Para produção, considere regras de indexação no MongoDB (indexar `cidade` e coordenadas), e usar geospatial indexes para buscas por proximidade mais eficientes.
- O PDF deste projeto contém a documentação; caso queira, posso gerar imagens/screenshot da interface se você rodar o app e me enviar imagens para incluir no documento.

## Prints da interface
Não foram incluídos prints porque este ambiente não executa o Streamlit em UI aqui. Para gerar os prints:
1. Rode `streamlit run app.py` localmente.
2. Navegue até a página e use a tecla PrtScn ou ferramenta de captura para salvar imagens.
3. Envie as imagens que eu adiciono ao PDF se desejar.

