"""Mismatch Map: an offline explorer of evolutionary mismatch claims. Run with: streamlit run app.py"""
import streamlit as st

from mismatch_map import pages, render
from mismatch_map.data import DataError

st.set_page_config(page_title="Mismatch Map", page_icon=":material/balance:", layout="centered")

pages.html(render.CSS)
try:
    pages.get_data()
except DataError as error:
    st.error("A data file has a problem, so the explorer cannot start.")
    st.code(str(error))
    st.stop()

menu = [
    st.Page(pages.explore, title="Explore", default=True),
    st.Page(pages.guess_first, title="Guess first", url_path="guess"),
    st.Page(pages.compare, title="Compare", url_path="compare"),
    st.Page(pages.about, title="How ratings work", url_path="method"),
]
if "id" in st.query_params:  # the claim page has its own address, and is in the menu only while it is open
    menu.insert(1, st.Page(pages.one_claim, title="This claim", url_path="claim"))
st.navigation(menu, position="top").run()
