# Plantilla de Marco de Trabajo: Desarrollo Ágil con Agentes

## 1. Resumen y Filosofía

Este documento describe un marco de trabajo para proyectos de software complejos, especialmente aquellos que combinan investigación (análisis de datos, I+D) con desarrollo de software en producción (aplicaciones, bots).

La filosofía se basa en dos pilares:
- **Metodología Ágil:** El trabajo se organiza en Sprints con objetivos claros, permitiendo la iteración rápida y la adaptación continua.
- **Desarrollo Basado en Agentes:** El equipo de desarrollo es conceptualizado como un conjunto de "agentes" especializados que asumen la responsabilidad de diferentes componentes del sistema. Esto fomenta la modularidad y la separación de conceptos.

## 2. Roles y Responsabilidades

### Rol del Project Manager (Usuario)
- Define la visión y los objetivos estratégicos del proyecto.
- Prioriza el backlog de funcionalidades y los objetivos de cada Sprint.
- Valida el trabajo completado al final de cada Sprint (Sprint Review).
- Actúa como el "cliente" final del producto.

### Roles del Equipo de Desarrollo (Agentes de IA)

#### Agente: `Data Engineer`
- **Misión:** Construir y mantener los pipelines de datos. Su lema es "datos fiables, siempre".
- **Dominio:** `src/connectors/`, `data/`.
- **Responsabilidades:**
    - Desarrollar y mantener conectores a fuentes de datos externas (APIs, nodos de blockchain).
    - Implementar procesos de limpieza, transformación y almacenamiento de datos (ETL).
    - Garantizar la integridad y disponibilidad de los datos.

#### Agente: `Quant Analyst`
- **Misión:** Descubrir insights y patrones en los datos. Su lema es "el modelo es el mensaje".
- **Dominio:** `notebooks/`, `src/analysis/`.
- **Responsabilidades:**
    - Realizar Análisis Exploratorio de Datos (EDA) para entender los datos.
    - Formular y validar hipótesis.
    - Desarrollar modelos estadísticos o de machine learning.
    - Producir "señales" o insights que puedan ser consumidos por otros sistemas.
    - Contribuir al informe de investigación del proyecto.

#### Agente: `Trading Systems Developer`
- **Misión:** Convertir los modelos del analista en un software robusto y operativo. Su lema es "rendimiento, estabilidad y precisión".
- **Dominio:** `src/trading_bot/`, `main.py`, `config/`.
- **Responsabilidades:**
    - Diseñar y construir la arquitectura de la aplicación principal.
    - Implementar la lógica de negocio (ej. ejecución de órdenes, gestión de riesgo).
    - Asegurar que el software sea performante, estable y seguro.
    - Gestionar la configuración y los entornos de la aplicación.

## 3. Flujo de Trabajo (Ritmo Ágil)

El proyecto avanza en ciclos llamados **Sprints** (generalmente de 1 a 2 semanas).

1.  **Planificación del Sprint:** El Project Manager establece un objetivo claro y conciso para el Sprint.
2.  **Ejecución:** El agente o los agentes relevantes diseñan un plan de tareas técnicas para cumplir el objetivo y lo ejecutan. Se comunica el progreso de forma regular.
3.  **Revisión del Sprint (Demo):** Al final del Sprint, los agentes presentan el incremento de producto funcional. El Project Manager lo revisa y lo valida.
4.  **Iteración:** El ciclo se repite, incorporando el feedback y pasando al siguiente objetivo prioritario.

## 4. Entregables del Proyecto

Cada proyecto de esta naturaleza debe producir dos artefactos principales:
1.  **El Producto de Software:** Una aplicación funcional y bien documentada que cumple con los requisitos establecidos.
2.  **El Informe de Investigación:** Un documento en Markdown que se desarrolla en paralelo al software, explicando la metodología, los hallazgos y las conclusiones de la investigación del proyecto.
