from fastapi import FastAPI, File, UploadFile, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import Response
from rembg import remove
from PIL import Image
import io

app = FastAPI()

# CORS - Permite que tu sitio en Vercel llame a esta API
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # En producción, cambiar a tu dominio específico
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
def read_root():
    return {
        "status": "ok",
        "message": "EraseBG AI API - Background Removal Service",
        "version": "1.0"
    }

@app.post("/remove-background")
async def remove_background(file: UploadFile = File(...)):
    """
    Endpoint para remover fondo de imagen
    """
    try:
        # Leer imagen subida
        contents = await file.read()
        
        # Validar tamaño (max 10MB)
        if len(contents) > 10 * 1024 * 1024:
            raise HTTPException(status_code=400, detail="Image too large. Max 10MB")
        
        # Validar formato
        if file.content_type not in ["image/jpeg", "image/jpg", "image/png"]:
            raise HTTPException(status_code=400, detail="Invalid format. Use JPG or PNG")
        
        # Convertir a PIL Image
        input_image = Image.open(io.BytesIO(contents))
        
        # Remover fondo con REMBG
        output_image = remove(input_image)
        
        # Optimizar output para reducir tamaño
        output_buffer = io.BytesIO()
        output_image.save(
            output_buffer, 
            format="PNG",
            optimize=True,
            compress_level=6  # Balance entre calidad y tamaño
        )
        output_buffer.seek(0)
        
        # Retornar imagen procesada
        return Response(
            content=output_buffer.getvalue(),
            media_type="image/png",
            headers={
                "Content-Disposition": f"attachment; filename=no-bg-{file.filename}"
            }
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Processing error: {str(e)}")

@app.get("/health")
def health_check():
    """Endpoint para verificar que el servicio está funcionando"""
    return {"status": "healthy"}