
# PrintQueue – Streamlit Deployable

Este paquete organiza tu proyecto para **Streamlit Cloud** con un **único archivo principal `app.py`**.
La lógica está en módulos Python dentro de `core/`. Se incluye el código Go original en `go_src/` como referencia.

## Estructura
```
.
├── app.py                # (Main file path en Streamlit Cloud)
├── core/
│   ├── models.py
│   ├── queue_manager.py
│   ├── history_manager.py
│   └── processor.py
├── go_src/               # Copia de tus fuentes Go (no se ejecutan en Streamlit)
├── pages/
├── .streamlit/
│   └── config.toml
└── requirements.txt
```

## Ejecutar localmente
```bash
pip install -r requirements.txt
streamlit run app.py
```

## Deploy
- Sube este ZIP a **GitHub**.
- En **Streamlit Cloud**, selecciona el repo y en **Main file path**: `app.py`.
- Deploy.
