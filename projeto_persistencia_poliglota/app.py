import streamlit as st
import pandas as pd
from db_sqlite import SQLiteDB
from db_mongo import MongoDB
from geoprocessamento import haversine_distance_km, nearby_points
from streamlit_folium import st_folium
import folium
import geopandas as gpd

st.set_page_config(layout="wide", page_title="Persistência Poliglota + Geo")

st.title("Persistência Poliglota (SQLite + MongoDB) + Geo (Streamlit)")

# Initialize DBs
sql = SQLiteDB("data/local.db")
mongo = MongoDB("mongodb://localhost:27017/", "geo_project")

# Sidebar: Add city/state to SQLite
st.sidebar.header("Cadastrar cidade/estado (SQLite)")
with st.sidebar.form("city_form", clear_on_submit=True):
    city = st.text_input("Cidade")
    state = st.text_input("Estado")
    country = st.text_input("País", value="Brasil")
    submit_city = st.form_submit_button("Salvar cidade")
    if submit_city and city:
        sql.insert_city(city, state, country)
        st.sidebar.success(f"Cidade {city} salva.")

# Sidebar: Add point of interest to MongoDB
st.sidebar.header("Cadastrar ponto (MongoDB)")
with st.sidebar.form("poi_form", clear_on_submit=True):
    nome = st.text_input("Nome do local")
    descricao = st.text_area("Descrição")
    latitude = st.text_input("Latitude (ex: -7.11532)")
    longitude = st.text_input("Longitude (ex: -34.861)")
    city_for_poi = st.selectbox("Cidade associada (SQLite)", options=[""] + [c[1] for c in sql.list_cities()])
    submit_poi = st.form_submit_button("Salvar ponto")
    if submit_poi and nome and latitude and longitude:
        try:
            lat = float(latitude); lon = float(longitude)
            doc = {
                "nome_local": nome,
                "cidade": city_for_poi or None,
                "coordenadas": {"latitude": lat, "longitude": lon},
                "descricao": descricao
            }
            mongo.insert_point(doc)
            st.sidebar.success("Ponto salvo no MongoDB.")
        except Exception as e:
            st.sidebar.error("Erro: verifique as coordenadas. " + str(e))

st.markdown("## Cidades cadastradas (SQLite)")
cities = sql.list_cities()
if cities:
    df_c = pd.DataFrame(cities, columns=["id","cidade","estado","pais"])
    st.dataframe(df_c)
else:
    st.info("Nenhuma cidade cadastrada ainda.")

st.markdown("## Pontos de interesse (MongoDB)")
points = mongo.list_points(limit=200)
if points:
    df_p = pd.json_normalize(points)
    # normalize nested coords
    if "coordenadas.latitude" in df_p.columns:
        df_p = df_p.rename(columns={ "coordenadas.latitude":"latitude", "coordenadas.longitude":"longitude" })
    st.dataframe(df_p[["nome_local","cidade","descricao","latitude","longitude"]])
else:
    st.info("Nenhum ponto cadastrado no MongoDB.")

# Select a city and visualize
st.markdown("## Visualizar pontos por cidade")
city_choice = st.selectbox("Escolha uma cidade", options=[""] + [c[1] for c in cities])
if city_choice:
    matched = [p for p in points if p.get("cidade")==city_choice]
    st.write(f"Pontos encontrados: {len(matched)}")
    if matched:
        # build folium map centered in first point
        first = matched[0]["coordenadas"]
        m = folium.Map(location=[first["latitude"], first["longitude"]], zoom_start=12)
        for p in matched:
            lat = p["coordenadas"]["latitude"]; lon = p["coordenadas"]["longitude"]
            folium.Marker([lat, lon], tooltip=p["nome_local"], popup=p.get("descricao","")).add_to(m)
        st_data = st_folium(m, width=800, height=500)
    else:
        st.info("Nenhum ponto associado a essa cidade.")

# Proximidade: find nearby points
st.markdown("## Buscar pontos por proximidade")
col1, col2 = st.columns(2)
with col1:
    qlat = st.text_input("Latitude (busca)", value="")
    qlon = st.text_input("Longitude (busca)", value="")
with col2:
    radius_km = st.number_input("Raio (km)", value=10.0, step=1.0)
    if st.button("Buscar próximos"):
        try:
            qlatf = float(qlat); qlonf = float(qlon)
            nearby = nearby_points([qlatf,qlonf], points, radius_km)
            st.write(f"Encontrados {len(nearby)} pontos em até {radius_km} km:")
            if nearby:
                df_n = pd.DataFrame([{
                    "nome_local": p["nome_local"],
                    "cidade": p.get("cidade"),
                    "descricao": p.get("descricao"),
                    "latitude": p["coordenadas"]["latitude"],
                    "longitude": p["coordenadas"]["longitude"],
                    "dist_km": haversine_distance_km(qlatf, qlonf,
                                                      p["coordenadas"]["latitude"],
                                                      p["coordenadas"]["longitude"])
                } for p in nearby])
                st.dataframe(df_n.sort_values("dist_km"))
                # map
                m2 = folium.Map(location=[qlatf, qlonf], zoom_start=12)
                folium.Circle(location=[qlatf, qlonf], radius=radius_km*1000, color="#3186cc", fill=False).add_to(m2)
                for p in nearby:
                    lat = p["coordenadas"]["latitude"]; lon = p["coordenadas"]["longitude"]
                    folium.Marker([lat, lon], tooltip=p["nome_local"]).add_to(m2)
                st_folium(m2, width=800, height=450)
        except Exception as e:
            st.error("Erro na busca: " + str(e))

st.markdown("---")
st.markdown("### Observações")
st.markdown("- Conecte um MongoDB local (ou Atlas) em db_mongo.py.")
st.markdown("- O arquivo SQLite é criado em `data/local.db`.")
