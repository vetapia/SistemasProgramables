/// @description Cerrar socket UDP al salir

if (servidor >= 0) {
    network_destroy(servidor);
}