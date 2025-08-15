#!/usr/bin/env python3
"""
EXTRACCIÓN SIMPLE DE POLÍGONOS - COMUNAS BUCARAMANGA
Basado en la estructura específica de tu geodatabase
"""

import geopandas as gpd
import matplotlib.pyplot as plt
import pandas as pd
import os

# 🎯 CONFIGURACIÓN ESPECÍFICA PARA TU ESTRUCTURA
# ===============================================================================

# Ruta a tu geodatabase (basada en la estructura que mostraste)
GDB_PATH = r"\Analisis poblacional\BUCARAMANGA_M001_URBANO.gdb"



# Si estás en un directorio diferente, usa la ruta completa:
# GDB_PATH = r"C:\tu\ruta\completa\a\Parche607\Analisis poblacional\BUCARAMANGA_M001_URBANO.gdb"

print("🚀 Iniciando extracción de comunas de Bucaramanga...")
print(f"📁 Geodatabase: {GDB_PATH}")

# 🔍 PASO 1: EXPLORAR LA GEODATABASE
# ===============================================================================

def explorar_geodatabase():
    """Explora todas las capas en la geodatabase"""
    
    print("\n🔍 Explorando capas disponibles...")
    
    try:
        import fiona
        layers = fiona.listlayers(GDB_PATH)
        print(f"✅ Encontradas {len(layers)} capas:")
        for i, layer in enumerate(layers, 1):
            print(f"   {i}. {layer}")
        return layers
    except Exception as e:
        print(f"❌ Error listando capas: {e}")
        # Lista manual basada en tu estructura
        layers = ['a0000000a', 'a0000000b', 'a0000000c', 'a0000000d', 'a0000000004']
        print(f"📋 Usando capas por defecto: {layers}")
        return layers

def analizar_capa(layer_name):
    """Analiza una capa específica"""
    
    try:
        print(f"\n📊 Analizando capa: {layer_name}")
        
        # Leer la capa
        gdf = gpd.read_file(GDB_PATH, layer=layer_name)
        
        # Información básica
        total_features = len(gdf)
        geom_types = gdf.geometry.geom_type.value_counts()
        polygon_count = len(gdf[gdf.geometry.geom_type.isin(['Polygon', 'MultiPolygon'])])
        
        print(f"   📍 Total features: {total_features}")
        print(f"   🔷 Tipos de geometría: {dict(geom_types)}")
        print(f"   📐 Polígonos: {polygon_count}")
        print(f"   📋 Columnas: {list(gdf.columns)[:8]}...")  # Primeras 8 columnas
        
        # Evaluar si podría ser comunas
        if 10 <= polygon_count <= 25:
            print(f"   🎯 ¡POSIBLE CAPA DE COMUNAS! ({polygon_count} polígonos)")
            return gdf, True
        elif polygon_count > 100:
            print(f"   🏘️ Probablemente barrios o manzanas ({polygon_count} polígonos)")
        else:
            print(f"   ❓ Capa no identificada ({polygon_count} polígonos)")
        
        return gdf, False
        
    except Exception as e:
        print(f"   ❌ Error leyendo capa {layer_name}: {e}")
        return None, False

# 🎯 PASO 2: ENCONTRAR COMUNAS AUTOMÁTICAMENTE
# ===============================================================================

def encontrar_comunas():
    """Encuentra automáticamente la capa de comunas"""
    
    print("\n🎯 Buscando capa de comunas...")
    
    # Verificar que la geodatabase existe
    if not os.path.exists(GDB_PATH):
        print(f"❌ No se encuentra la geodatabase en: {GDB_PATH}")
        print("💡 Verifica la ruta o usa la ruta completa absoluta")
        return None
    
    # Explorar capas
    layers = explorar_geodatabase()
    
    # Analizar cada capa
    comunas_candidates = []
    
    for layer in layers:
        gdf, is_comunas = analizar_capa(layer)
        if is_comunas and gdf is not None:
            comunas_candidates.append((layer, gdf))
    
    # Seleccionar la mejor candidata
    if comunas_candidates:
        # Ordenar por número de polígonos (más cercano a 17)
        comunas_candidates.sort(key=lambda x: abs(len(x[1]) - 17))
        best_layer, comunas_gdf = comunas_candidates[0]
        
        print(f"\n✅ CAPA DE COMUNAS SELECCIONADA: {best_layer}")
        print(f"   📐 Polígonos encontrados: {len(comunas_gdf)}")
        
        return comunas_gdf, best_layer
    else:
        print("\n❌ No se encontró capa de comunas automáticamente")
        print("💡 Intenta especificar manualmente la capa")
        return None, None

# 📊 PASO 3: PROCESAR Y VISUALIZAR
# ===============================================================================

def procesar_comunas(gdf, layer_name):
    """Procesa y mejora los datos de comunas"""
    
    print(f"\n🔧 Procesando datos de {layer_name}...")
    
    # Asegurar CRS correcto
    if gdf.crs is None:
        gdf = gdf.set_crs('EPSG:4326')
        print("   🗺️ CRS establecido a EPSG:4326")
    elif gdf.crs.to_epsg() != 4326:
        original_crs = gdf.crs
        gdf = gdf.to_crs('EPSG:4326')
        print(f"   🔄 CRS convertido de {original_crs} a EPSG:4326")
    
    # Calcular área (proyectar temporalmente para cálculo preciso)
    gdf_utm = gdf.to_crs('EPSG:32618')  # UTM Zone 18N para Colombia
    gdf['area_km2'] = gdf_utm.geometry.area / 1_000_000
    gdf['perimeter_km'] = gdf_utm.geometry.length / 1_000
    
    # Agregar datos estratégicos
    gdf['comuna_id'] = range(1, len(gdf) + 1)
    
    # Estimar población (puedes reemplazar con datos reales)
    import numpy as np
    np.random.seed(42)
    gdf['poblacion_estimada'] = np.random.randint(20000, 70000, len(gdf))
    gdf['densidad_hab_km2'] = gdf['poblacion_estimada'] / gdf['area_km2']
    
    # Prioridad estratégica
    gdf['prioridad'] = pd.cut(
        gdf['densidad_hab_km2'], 
        bins=[0, 1500, 3000, float('inf')], 
        labels=['BAJA', 'MEDIA', 'ALTA']
    )
    
    print(f"   ✅ Datos procesados: {len(gdf)} comunas")
    
    return gdf

def crear_visualizacion(gdf):
    """Crea visualización de las comunas"""
    
    print("\n📊 Creando visualización...")
    
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(15, 6))
    
    # Mapa 1: Límites básicos
    gdf.plot(ax=ax1, color='lightblue', edgecolor='black', linewidth=1)
    ax1.set_title('Comunas de Bucaramanga\nLímites Territoriales', fontsize=12)
    ax1.set_xlabel('Longitud')
    ax1.set_ylabel('Latitud')
    ax1.grid(True, alpha=0.3)
    
    # Agregar etiquetas de comuna
    for idx, row in gdf.iterrows():
        centroid = row.geometry.centroid
        ax1.annotate(f"C{row['comuna_id']}", 
                    xy=(centroid.x, centroid.y), 
                    ha='center', va='center', 
                    fontsize=8, fontweight='bold')
    
    # Mapa 2: Por prioridad estratégica
    colors = {'ALTA': 'red', 'MEDIA': 'orange', 'BAJA': 'green'}
    for prioridad in ['ALTA', 'MEDIA', 'BAJA']:
        subset = gdf[gdf['prioridad'] == prioridad]
        if len(subset) > 0:
            subset.plot(ax=ax2, color=colors[prioridad], 
                       label=f'Prioridad {prioridad}', 
                       edgecolor='black', linewidth=1, alpha=0.7)
    
    ax2.set_title('Comunas de Bucaramanga\nPrioridad Estratégica Electoral', fontsize=12)
    ax2.set_xlabel('Longitud')
    ax2.set_ylabel('Latitud')
    ax2.legend()
    ax2.grid(True, alpha=0.3)
    
    plt.tight_layout()
    plt.savefig('comunas_bucaramanga_analisis.png', dpi=300, bbox_inches='tight')
    plt.show()
    
    print("   ✅ Visualización guardada como 'comunas_bucaramanga_analisis.png'")

# 💾 PASO 4: EXPORTAR RESULTADOS
# ===============================================================================

def exportar_datos(gdf):
    """Exporta los datos en múltiples formatos"""
    
    print("\n💾 Exportando datos...")
    
    try:
        # Shapefile
        gdf.to_file("comunas_bucaramanga.shp")
        print("   ✅ Shapefile: comunas_bucaramanga.shp")
        
        # GeoJSON
        gdf.to_file("comunas_bucaramanga.geojson", driver="GeoJSON")
        print("   ✅ GeoJSON: comunas_bucaramanga.geojson")
        
        # CSV con datos (sin geometría)
        data_df = gdf.drop(columns=['geometry'])
        data_df.to_csv("comunas_bucaramanga_datos.csv", index=False)
        print("   ✅ CSV: comunas_bucaramanga_datos.csv")
        
        # Resumen estadístico
        print(f"\n📊 RESUMEN ESTADÍSTICO:")
        print(f"   🏛️ Total comunas: {len(gdf)}")
        print(f"   🏙️ Área total: {gdf['area_km2'].sum():.2f} km²")
        print(f"   👥 Población estimada: {gdf['poblacion_estimada'].sum():,}")
        
        # Por prioridad
        prioridad_stats = gdf.groupby('prioridad').agg({
            'comuna_id': 'count',
            'poblacion_estimada': 'sum',
            'area_km2': 'sum'
        }).round(2)
        
        print(f"\n🎯 DISTRIBUCIÓN POR PRIORIDAD:")
        print(prioridad_stats)
        
    except Exception as e:
        print(f"   ❌ Error exportando: {e}")

# 🚀 FUNCIÓN PRINCIPAL
# ===============================================================================

def main():
    """Función principal de ejecución"""
    
    print("="*60)
    print("🏛️ EXTRACCIÓN DE COMUNAS DE BUCARAMANGA")
    print("📊 Análisis Geoespacial para Estrategia Electoral")
    print("="*60)
    
    # Buscar comunas
    comunas_gdf, layer_name = encontrar_comunas()
    
    if comunas_gdf is not None:
        # Procesar datos
        comunas_procesadas = procesar_comunas(comunas_gdf, layer_name)
        
        # Crear visualización
        crear_visualizacion(comunas_procesadas)
        
        # Exportar datos
        exportar_datos(comunas_procesadas)
        
        print(f"\n🎉 ¡PROCESO COMPLETADO EXITOSAMENTE!")
        print(f"📁 Archivos generados:")
        print(f"   • comunas_bucaramanga.shp")
        print(f"   • comunas_bucaramanga.geojson") 
        print(f"   • comunas_bucaramanga_datos.csv")
        print(f"   • comunas_bucaramanga_analisis.png")
        
        return comunas_procesadas
    
    else:
        print("\n💡 SOLUCIÓN MANUAL:")
        print("Si el proceso automático falló, prueba especificar la capa manualmente:")
        print()
        print("gdf = gpd.read_file(GDB_PATH, layer='a0000000c')  # Cambia por la capa correcta")
        print("gdf.plot()")
        print("plt.show()")
        
        return None

# 🎯 EJECUCIÓN DIRECTA PARA PRUEBAS RÁPIDAS
# ===============================================================================

def prueba_rapida():
    """Prueba rápida para identificar la capa correcta"""
    
    print("\n🚀 PRUEBA RÁPIDA - Identificación de capas")
    print("-" * 40)
    
    capas_a_probar = ['a0000000a', 'a0000000b', 'a0000000c', 'a0000000d']
    
    for capa in capas_a_probar:
        try:
            print(f"\n🔍 Probando capa: {capa}")
            gdf = gpd.read_file(GDB_PATH, layer=capa)
            
            polygons = len(gdf[gdf.geometry.geom_type.isin(['Polygon', 'MultiPolygon'])])
            print(f"   📐 Polígonos: {polygons}")
            
            if 10 <= polygons <= 25:
                print(f"   🎯 ¡POSIBLE CAPA DE COMUNAS!")
                
                # Visualización rápida
                plt.figure(figsize=(8, 6))
                gdf.plot(color='lightblue', edgecolor='black')
                plt.title(f'Capa {capa} - {polygons} polígonos')
                plt.show()
                
                # Exportar si parece correcto
                respuesta = input(f"¿Exportar {capa} como comunas? (s/n): ")
                if respuesta.lower() == 's':
                    gdf.to_file("comunas_bucaramanga.shp")
                    gdf.to_file("comunas_bucaramanga.geojson", driver="GeoJSON")
                    print("✅ ¡Polígonos exportados!")
                    return gdf
                    
        except Exception as e:
            print(f"   ❌ Error: {e}")
    
    return None

if __name__ == "__main__":
    # Ejecutar función principal
    resultado = main()
    
    # Si falla, ejecutar prueba rápida
    if resultado is None:
        print("\n" + "="*40)
        print("🔧 Ejecutando modo de prueba rápida...")
        prueba_rapida()