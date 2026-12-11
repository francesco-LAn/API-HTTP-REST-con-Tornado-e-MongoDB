import asyncio
import tornado.web
import tornado.escape
import json
from bson import ObjectId
from pymongo import AsyncMongoClient

client = AsyncMongoClient("mongodb://localhost:27017")
db = client["media_db"]
media_collection = db["media"]

class MediaHandler(tornado.web.RequestHandler):

    async def get(self):
        filtro = {}  #Dizionari che corrisponde al filtro della query

        title = self.get_query_argument("title", None)      #get query arg. da errore se il campo non c'è, con None viene assegnato questo in caso di mancato ritrovamento
        category = self.get_query_argument("category",None)
        genre = self.get_query_argument("genre",None)
        min_rating = self.get_query_argument("min_rating",None)

        lista_query = [title,category,genre,min_rating]

        if title:
            filtro["title"] = title

        if category:
            filtro["category"] = category

        if genre:    
            filtro["genre"] = genre

        if min_rating:
            filtro["min_rating"] = min_rating


        print(lista_query)
        print(filtro)

        richiesta = await media_collection.find(filtro).to_list()
        print(richiesta)
        self.write({"richiesta":richiesta})

    async def post(self):
        pass


class MediaHandler_id(tornado.web.RequestHandler):

    async def get(self):
        pass

    async def put(self):
            pass
    
    async def delete(self):
        pass

def make_app():
    return tornado.web.Application([
        (r"/media", MediaHandler),
        (r"/media/([0-9a-fA-F]{24})", MediaHandler_id)
    ])


async def main():
    app = make_app()
    app.listen(8888)
    print("Server avviato su http://localhost:8888/media")
    await asyncio.Event().wait()


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\nServer arrestato.")
    except Exception as e:
        print(f"Errore critico: {e}")
