{
    "name": "Restaurant Waitlist",
    "version": "19.0.1.0.0",
    "summary": "Manage restaurant customer waitlists",
    "category": "Restaurant",
    "author": "Yojeved",
    "license": "LGPL-3",
    "depends": ["base", "pos_restaurant"],
    "data": [
        "security/ir.model.access.csv",
        "views/waitlist_views.xml",
        "views/waitlist_assign_table_wizard_views.xml",
    ],
    "assets": {
        "point_of_sale._assets_pos": [
            "restaurant_waitlist/static/src/app/screens/floor_screen/waitlist_floor_screen.js",
            "restaurant_waitlist/static/src/app/screens/floor_screen/waitlist_floor_screen.xml",
            "restaurant_waitlist/static/src/app/screens/floor_screen/waitlist_floor_screen.scss",
        ],
    },
    "installable": True,
    "application": True,
}
