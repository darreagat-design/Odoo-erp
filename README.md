# Restaurant Waitlist on Odoo

Este proyecto levanta Odoo 19 con Docker y carga un addon personalizado llamado `restaurant_waitlist`.

## Como funciona el proyecto

- `docker-compose.yml`
  Levanta los contenedores de Odoo y PostgreSQL.
  La carpeta local `./addons` se monta en `/mnt/extra-addons`, por lo que Odoo detecta los addons personalizados que pongamos ahi.

- `addons/restaurant_waitlist`
  Es el modulo personalizado que extiende Restaurante / POS Restaurant con una lista de espera.

## Como se conecta todo con Odoo

- `__manifest__.py`
  Define el modulo para Odoo: nombre, dependencias, vistas, permisos y assets frontend.
  Tambien indica que depende de `pos_restaurant`, por eso puede integrarse con la vista de mesas del restaurante.

- `__init__.py`
  Hace que Python cargue el modulo y sus modelos.

- `models/`
  Aqui esta la logica de negocio en Python.
  Por ejemplo:
  - el modelo `restaurant.waitlist`
  - los campos como `name`, `phone`, `party_size`, `state`, `table_id`
  - los metodos que cambian estado o crean registros desde POS

- `security/ir.model.access.csv`
  Define permisos de lectura, escritura, creacion y borrado para los modelos del addon.

- `views/`
  Contiene las vistas backend de Odoo:
  - lista
  - formulario
  - kanban
  - busqueda
  - wizard de asignacion de mesa
  - menu y accion del modulo

- `static/`
  Contiene la parte frontend del POS.
  Aqui se extiende la pantalla `FloorScreen` de `pos_restaurant` para mostrar un panel lateral de lista de espera dentro de la ruta:
  `http://localhost:8069/pos/ui/.../floor`

## Flujo general

1. Odoo arranca y lee `__manifest__.py`.
2. Importa `__init__.py` y registra los modelos Python.
3. Carga seguridad y vistas XML.
4. Si se actualiza el modulo, sincroniza la base de datos con los campos nuevos.
5. El backend usa las vistas XML y los metodos Python.
6. El POS carga los assets declarados en el manifest.
7. El panel del floor plan usa JS para consultar y crear registros de waitlist por ORM/RPC.

## Resumen corto

La integracion completa se logra combinando:

- `models` para datos y logica
- `security` para permisos
- `views` para interfaz backend
- `static` para interfaz POS
- `__init__` y `__manifest__` para que Odoo descubra y cargue el addon
