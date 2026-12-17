from html import escape

import streamlit as st
from simple_salesforce import Salesforce
from simple_salesforce.exceptions import SalesforceAuthenticationFailed

from eco import HEADERS, TEMPLATE, InputError, credentials, export, lookup, orders


def teams(rows):
    def line(values, tag):
        return "<tr>" + "".join(
            f'<{tag} style="border:1px solid #b7c3cf;padding:5px 10px;text-align:left">'
            f'{escape(str(value))}</{tag}>' for value in values
        ) + "</tr>"

    table = line(HEADERS, "th") + "".join(line(row, "td") for row in rows)
    st.html("""
    <div id="eco-results">
      <button style="cursor:pointer;background:#4849a5;color:white;border:0;border-radius:8px;
        padding:10px 18px;font:inherit">Copier le tableau pour Teams</button>
      <span role="status"></span>
      <div style="overflow:auto;max-height:460px;margin-top:12px">
        <table style="border-collapse:collapse;white-space:nowrap;width:100%">
    """ + table + """
        </table>
      </div>
    </div>
    <script>
    (() => {
      const root = document.getElementById('eco-results');
      const table = root.querySelector('table');
      const status = root.querySelector('span');
      root.querySelector('button').onclick = async () => {
        try {
          const text = Array.from(table.rows, row =>
            Array.from(row.cells, cell => cell.textContent).join('\\t')).join('\\n');
          await navigator.clipboard.write([new ClipboardItem({
            'text/html': new Blob([table.outerHTML], {type:'text/html'}),
            'text/plain': new Blob([text], {type:'text/plain'})
          })]);
          status.textContent = ' Tableau copié.';
        } catch {
          const range = document.createRange();
          range.selectNode(table);
          window.getSelection().removeAllRanges();
          window.getSelection().addRange(range);
          status.textContent = ' Tableau sélectionné. Faites Ctrl+C pour le copier.';
        }
      };
    })();
    </script>
    """, unsafe_allow_javascript=True)


st.set_page_config(page_title="ECO ID Finder", layout="wide")
st.title("ECO ID Finder")
st.caption("Salesforce Service Cloud  /  Ecommerce  ·  GB et FR")
with st.sidebar:
    st.subheader("Connexion Salesforce")
    st.code(TEMPLATE, language="toml")
    st.write("**login** pour la production · **test** pour la sandbox")
    st.info("Le bloc masqué est transmis au serveur Streamlit pour la connexion. "
            "Utilisez uniquement une instance de confiance.")
    if st.button("Effacer la session"):
        st.session_state.clear()
        st.rerun()

with st.form("search", clear_on_submit=True):
    block = st.text_input("Collez les quatre lignes de connexion en une fois", type="password")
    raw = st.text_area("Commandes · copiez les trois colonnes Excel avec ou sans en-tête",
                       placeholder="Order Number\tCustomer Number\tSite\n100000001\t20000001\tdior_gb",
                       height=170)
    st.caption("dior_gb → GB · tout autre site → FR. Les champs sont vidés après envoi.")
    submit = st.form_submit_button("Rechercher les Global ID", type="primary")

if submit:
    st.session_state.pop("results", None)
    try:
        rows = orders(raw)
        config = credentials(block)
        with st.spinner("Recherche dans Salesforce…"):
            result, conflicts = lookup(Salesforce(**config), rows)
            st.session_state.results = result, conflicts, config["domain"]
    except InputError as error:
        st.error(str(error))
    except SalesforceAuthenticationFailed:
        st.error("Connexion refusée. Vérifiez le compte, le mot de passe, le jeton et le domaine.")
    except Exception:
        st.error("Recherche interrompue. Vérifiez la connexion et les droits API Salesforce.")

if "results" in st.session_state:
    result, conflicts, domain = st.session_state.results
    total = len(result)
    count = sum(bool(row[-1]) for row in result)
    env = "Production" if domain == "login" else "Sandbox"
    st.subheader(f"{env} · {count} commandes sur {total} avec Global ID")
    if count < total:
        st.warning(f"{total-count-conflicts} sans correspondance et {conflicts} avec plusieurs "
                   "Global ID distincts. Ces cellules restent vides.")
    st.download_button("Télécharger le CSV", export(result).encode("utf-8-sig"),
                       "eco_global_ids.csv", "text/csv", on_click="ignore")
    teams(result)

