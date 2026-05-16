from fastapi import FastAPI,  Request
from datetime import date
from models import EventoCreate,Salida,EventoUpdate,EventoSalida,Evento,EventosSalida,EventoReprogramado, CambioEstatus
from dao import Conexion, EventoDAO
import uvicorn

app=FastAPI()

@app.get("/",tags=["Inicio"],summary="Home")
def home():
    return "Bienvenido a la APIRest de Eventos"
#Crear Evento
@app.post("/eventos",tags=["Eventos"],summary="Crear Evento",response_model=Salida)
async def crearEvento(request:Request, evento:EventoCreate)->Salida:
    eventoDAO=EventoDAO(request.app.cn.db)
    return eventoDAO.agregar(evento)

#Consultar todos los eventos
@app.get("/eventos",tags=["Eventos"],summary="Listar Eventos",response_model=EventosSalida)
async def listarEventos(request:Request)->EventosSalida:
    eventoDAO=EventoDAO(request.app.cn.db)
    return eventoDAO.consultaGeneral()

#Consultar evento por id
@app.get("/eventos/{idEvento}",tags=["Eventos"],summary="Listar Evento",response_model=EventoSalida)
def listarEvento(request:Request, idEvento:str)->EventoSalida:
    eventoDAO=EventoDAO(request.app.cn.db)
    return eventoDAO.consultaPorID(idEvento)
#Modificar evento
@app.put("/eventos/{idEvento}",tags=["Eventos"],summary="Modificar evento en base a su ID",response_model=Salida)
def modificarEvento(request: Request, idEvento:str,evento:EventoUpdate)->Salida:
    eventoDAO=EventoDAO(request.app.cn.db)
    return eventoDAO.modificar(idEvento, evento)

#Consultar eventos por estatus
@app.get("/eventos/estatus/{estatus}",tags=["Eventos"],summary="Consultar eventos pos estatus",response_model=EventosSalida)
def consultarEventosPorEstatus(request:Request, estatus:str)->EventosSalida:
  eventoDAO=EventoDAO(request.app.cn.db)
  return eventoDAO.consultaPorEstatus(estatus)

#Reprogramar un evento 
@app.put("/eventos/reprogramar/{idEvento}",tags=["Eventos"],summary="Reprogramar Evento",response_model=Salida)
def reprogramarEvento(request:Request, idEvento:str,evento:EventoReprogramado):
    eventoDAO=EventoDAO(request.app.cn.db)
    return eventoDAO.reprogramar(idEvento, evento)

#Cambiar el estatus de un evento
@app.put("/eventos/modificar/estatus/",tags=["Eventos"],summary="Cambio de estatus de un evento",response_model=Salida)
def cambioEstatusEvento(request: Request, idEvento:str, estatus:str)->Salida:
    eventoDAO = EventoDAO(request.app.cn.db)
    return eventoDAO.cambioEstatus(idEvento, estatus)

#ELiminar Evento por id
@app.delete("/evento/{idEvento}", tags=["Eventos"], summary="Eliminación de eventos por estatus", response_model=Salida)
def eliminarEvento (request:Request, idEvento:str)-> Salida:
    eventoDAO = EventoDAO (request.app.cn.db)
    return eventoDAO.eliminarEvento(idEvento)

@app.on_event('startup')
def startup():
    conexion = Conexion()
    app.cn=conexion 

@app.on_event('shutdown')
def shutdown():
    app.cn.cerrar()
    

if __name__ == '__main__':
   uvicorn.run("main:app",reload=True)