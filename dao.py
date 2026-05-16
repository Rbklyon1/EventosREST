from pymongo import MongoClient
from datetime import datetime
from models import EventoCreate, Salida, EventosSalida, EventoSalida, EventoUpdate, EventoReprogramado, CambioEstatus
from bson import ObjectId
DATABASEURL='mongodb://localhost:27017/'
DATABASE='EventosDB'
class Conexion:
    _cliente=None
    _db=None
    def __init__(self):
        try:
            self._cliente=MongoClient(DATABASEURL) 
            self._db = self._cliente.EventosDB #Con una variable de configuración
            #self._db=self._cliente[DATABASE] #De manera directa 
            print(f"Conectando con la BD {DATABASE}")
        except Exception as ex:
            print (f'Error al conectar con la base de datos a causa de: {ex}')

    def cerrar(self):
        try:
            self._cliente.close()
            print(f"Cerrando conexión con la BD")
        except Exception as ex:
            print(f"Error al cerrar la conexión con la BD a casusa de: {ex}")
    
    @property
    def db(self):
        return self._db
            
class EventoDAO:
    def __init__(self, db):
        self.db=db
        self.col=self.db.eventos
        self.view=self.db.eventosView
    def agregar(self, evento:EventoCreate):
        salida=Salida(codigo=0, mensaje='')
        try:     
            data=evento.model_dump()
            data['fechaRegistro']=datetime.today()
            data['estatus']='Captura'
            data['participantes']=0
            result=self.col.insert_one(data)
            salida.codigo=201
            salida.mensaje= "Evento creado de manera exitosa con id:"+str(result.inserted_id)
        except Exception as ex:
            salida.codigo=500
            salida.mensaje=f"Error:{ex}"
        return salida
    
    def consultaGeneral(self):
        salida=EventosSalida(codigo=200, mensaje="", eventos=[])
        try:
            salida.codigo=200
            salida.mensaje="listado de Eventos"
            salida.eventos=list(self.view.find())
        except Exception as ex:
            salida.codigo=404
            salida.mensaje=f"error al consultar los eventos, {ex}"
        return salida

    def consultaPorID(self, idEvento:str):
        salida=EventoSalida(codigo=0, mensaje="", evento=None)
        try:
            salida.codigo=200
            salida.mensaje="Evento"
            salida.evento=self.view.find_one({"idEvento":idEvento})
            
        except Exception as ex:
            salida.codigo=400
            salida.mensaje=f"Error:{ex}"
            salida.evento=None
        return salida
    
    def consultaPorEstatus(self, estatus):
        salida=EventosSalida(codigo=0, mensaje="", eventos=[])
        estatus_permitidos=['Captura', 'Revision', 'Rechazado', 'Autorizado', 'Cancelado',
             'Planeacion', 'Difusion', 'Pospuesto', 'Proceso',' Finalizado']
        if estatus not in estatus_permitidos:
            salida=EventosSalida(codigo=404,mensaje="el estatus no es un valor permitido",eventos=None)
        else:
            try:
                salida.codigo=200
                salida.mensaje="Evento"
                salida.eventos=list(self.view.find({"estatus":estatus}))
            except Exception as ex:
                salida.codigo=500
                salida.mensaje=f"Error:{ex}"
        return salida
    
    def modificar(self, idEvento:str, evento:EventoUpdate):
        eventoRec=self.view.find_one({"idEvento":idEvento})
        salida=Salida(codigo=0, mensaje="")
        if eventoRec:
            data = evento.model_dump(exclude_unset=True)
            result=None

            if eventoRec['estatus'] == 'Captura':
                if data.keys():
                    result = self.col.update_one({"_id":ObjectId(idEvento)},
                                                 {"$set":data})
                
                else: 
                    salida.codigo=500
                    salida.mensaje=f"debe proporcionar un valor a modificar."
                    
            elif eventoRec['estatus'] == 'Difusion' and data.__contains__('cupo'):
                result = self.col.update_one({"_id":ObjectId(idEvento)},
                                                 {"$set":{"cupo":data['cupo']}})
            if result!=None and result.modified_count>0:
                salida.codigo=200
                salida.mensaje=f"El evento con id: {idEvento}, se modificó con exito"
            
            else: 
                salida.codigo=404
                salida.mensaje=f"El estatus del Evento no es Captura o Difusion"
        else: 
            salida.codigo=404
            salida.mensaje=f"El evento con id:{idEvento} no existe"
        return salida
    
    def reprogramar(self, idEvento, evento:EventoReprogramado):
        respuesta=self.consultaPorID(idEvento)
        salida=Salida(codigo=0,mensaje="")
        if respuesta.codigo==200:
            if respuesta.evento['estatus']=='Planeacion':
                data=evento.model_dump(exclude_unset=True)
                result=self.col.update_one({"_id":ObjectId(idEvento)},{"$set":data})
                if result.modified_count>0:
                    salida.codigo=200
                    salida.mensaje=f"Evento con id:{idEvento} reprogramado exitosamente."
                else:
                    salida.codigo=500
                    salida.mensaje="El evento no existe o no se pudo reprogramar con exito"
            else:
                salida.codigo=404
                salida.mensaje="El evento no se encuentra en planeación para su reprogramación."
        else:
            salida.codigo=404
            salida.mensaje=f"El evento con id:{idEvento} no existe."
        return salida
    
    def cambioEstatus(self, idEvento, evento:CambioEstatus):
        respuesta = self.consultaPorID(idEvento)
        salida = Salida(codigo=0, mensaje="")

        if respuesta.codigo == 200 and respuesta.evento!=None:  # Validación 1: existe el evento

            estatusActual = respuesta.evento["estatus"]
            nuevoEstatus = evento.estatus

            cambioValido = False

            if estatusActual == "Captura":  # Validación 2
                if nuevoEstatus == "Revision":
                    cambioValido = True

            elif estatusActual == "Revision":  # Validaciones 3 y 5
                if nuevoEstatus == "Rechazado" or nuevoEstatus == "Cancelado" or nuevoEstatus == "Autorizado":
                    cambioValido = True

            elif estatusActual == "Rechazado":  # Validación 4
                if nuevoEstatus == "Captura":
                    cambioValido = True

            elif estatusActual == "Autorizado":  # Validación 6
                if nuevoEstatus == "Planeacion":
                    cambioValido = True

            elif estatusActual == "Planeacion":  # Validación 7
                if nuevoEstatus == "Difusion" or nuevoEstatus == "Pospuesto":
                    cambioValido = True

            elif estatusActual == "Pospuesto":  # Validación 8
                if nuevoEstatus == "Difusion":
                    cambioValido = True

            elif estatusActual == "Difusion":  # Validación 9
                if nuevoEstatus == "Proceso":
                    cambioValido = True

            elif estatusActual == "Proceso":  # Validación 10
                if nuevoEstatus == "Cancelado" or nuevoEstatus == "Finalizado":
                    cambioValido = True

            if cambioValido:
                # data = evento.model_dump(exclude_unset=True)

                result = self.col.update_one(
                    {"_id": ObjectId(idEvento)},
                    {"$set": {"estatus": evento.estatus}}
                )

                if result.modified_count > 0:
                    salida.codigo = 200
                    salida.mensaje = f"Se ha modificado el estatus del evento con id: {idEvento} exitosamente."
                else:
                    salida.codigo = 500
                    salida.mensaje = f"No se pudo modificar el estatus del evento con id: {idEvento}."
            else:
                salida.codigo = 404
                salida.mensaje = f"No se puede cambiar el estatus de {estatusActual} a {nuevoEstatus}."

        else:
            salida.codigo = 404
            salida.mensaje = f"El evento con id: {idEvento} no existe."

        return salida
    
    def eliminarEvento(self, idEvento):
        respuesta = self.consultaPorID(idEvento)
        salida = Salida(codigo=0, mensaje="")

        if respuesta.codigo == 200 and respuesta.evento!=None:

            estatusActual = respuesta.evento["estatus"]
            if estatusActual== "Cancelado":

                result = self.col.delete_one(
                    {"_id": ObjectId(idEvento)}
                )

                if result.deleted_count > 0:
                    salida.codigo = 200
                    salida.mensaje = "El evento se ha eliminado con exito"

                else:
                    salida.codigo = 404
                    salida.mensaje = "No se pudo eliminar el evento"

            else:
                salida.codigo = 404
                salida.mensaje = "Solo se pueden eliminar eventos cancelados"

        else:
            salida.codigo = 404
            salida.mensaje = f"El evento con el id: {idEvento} no existe"

        return salida