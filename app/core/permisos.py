"""Qué funciones de la API puede usar un perfil, sacado de las mismas reglas que las protegen."""

from collections.abc import Iterable, Iterator

from fastapi.dependencies.models import Dependant
from fastapi.routing import APIRoute, RouteContext, iter_route_contexts
from starlette.routing import BaseRoute

from app.dependencies import RequiereRol, current_user

ORDEN_METODOS = {"GET": 0, "POST": 1, "PUT": 2, "PATCH": 3, "DELETE": 4}


def _dependencias(dep: Dependant) -> list[Dependant]:
    salida: list[Dependant] = []
    for sub in dep.dependencies:
        salida.append(sub)
        salida.extend(_dependencias(sub))
    return salida


def rutas_api(rutas: Iterable[BaseRoute]) -> Iterator[RouteContext]:
    """Rutas de la API documentadas, también las de los routers incluidos."""
    for ruta in iter_route_contexts(list(rutas)):
        if isinstance(ruta.original_route, APIRoute) and ruta.include_in_schema:
            yield ruta


def roles_permitidos(ruta: RouteContext) -> tuple[str, ...] | None:
    """Roles que exige la ruta, o None si no exige uno en particular."""
    for dep in _dependencias(ruta.dependant):
        if isinstance(dep.call, RequiereRol):
            return dep.call.roles
    return None


def permisos_del_rol(rutas: Iterable[BaseRoute], rol: str) -> list[dict[str, str]]:
    salida: list[tuple[int, str, int, dict[str, str]]] = []
    for ruta in rutas_api(rutas):
        roles = roles_permitidos(ruta)
        if roles is not None and rol not in roles:
            continue
        grupo = (ruta.tags or ["otros"])[0]
        path = ruta.path_format or ""
        for metodo in sorted(ruta.methods or ()):
            salida.append(
                (
                    int(str(grupo).split(".")[0]) if str(grupo)[:1].isdigit() else 99,
                    path,
                    ORDEN_METODOS.get(metodo, 9),
                    {
                        "grupo": str(grupo),
                        "metodo": metodo,
                        "ruta": path,
                        "resumen": ruta.summary or ruta.name or "",
                    },
                )
            )
    salida.sort(key=lambda x: (x[0], x[1], x[2]))
    return [item[3] for item in salida]


def acceso_de(ruta: RouteContext) -> list[str]:
    roles = roles_permitidos(ruta)
    if roles is not None:
        return list(roles)
    if any(dep.call is current_user for dep in _dependencias(ruta.dependant)):
        return ["sesion"]
    return ["publico"]
