import streamlit as st
import vtracer
import os

st.set_page_config(page_title="Raster to Vector Pro", layout="wide")
st.title("🎨 Advanced Vector Converter")

# Create two columns for the layout (Controls on the left, Image on the right)
col1, col2 = st.columns([1, 2])

with col1:
    st.subheader("⚙️ Vector Settings")
    st.write("Adjust these sliders to balance realism vs. editability.")
    
    # SLIDER 1: Speckle Filter (Detail size)
    filter_speckle = st.slider(
        "Ignore Small Details (Speckle)", 
        min_value=1, max_value=20, value=4, 
        help="1 = Keep every tiny dot (huge file). 20 = Ignore small dots for a cleaner image."
    )
    
    # SLIDER 2: Color Precision
    color_precision = st.slider(
        "Color Precision", 
        min_value=1, max_value=8, value=8, 
        help="8 = Maximum colors (more realistic). Lower numbers = fewer colors (blocky/posterized)."
    )
    
    # SLIDER 3: Layer Difference (Gradients)
    layer_difference = st.slider(
        "Color Blending (Layer Diff)", 
        min_value=2, max_value=32, value=16, 
        help="Lower = captures soft photographic shadows better by making more shapes. Higher = merges colors together."
    )
    
    # DROPDOWN: Shape Style
    mode = st.selectbox(
        "Curve Style", 
        ['spline', 'polygon'], 
        help="Spline = Smooth organic curves (best for nature). Polygon = sharp straight lines."
    )

with col2:
    uploaded_file = st.file_uploader("Upload your image here...", type=["jpg", "jpeg", "png"])

    if uploaded_file is not None:
        st.image(uploaded_file, caption="Original Image", width="stretch")
        
        if st.button("Convert with Current Settings", use_container_width=True):
            with st.spinner("Calculating shapes..."):
                
                file_ext = os.path.splitext(uploaded_file.name)[1]
                temp_in_path = os.path.abspath(f"temp_input{file_ext}")
                temp_out_path = os.path.abspath("temp_output.svg")
                
                try:
                    with open(temp_in_path, "wb") as f:
                        f.write(uploaded_file.getvalue())
                    
                    # Run vtracer USING YOUR CUSTOM SLIDER SETTINGS
                    vtracer.convert_image_to_svg_py(
                        temp_in_path,
                        temp_out_path,
                        colormode='color',
                        hierarchical='cutout',
                        mode=mode,
                        filter_speckle=filter_speckle,
                        color_precision=color_precision,
                        layer_difference=layer_difference,
                        corner_threshold=60,
                        length_threshold=4.0,
                        max_iterations=10,
                        splice_threshold=45,
                        path_precision=8
                    )
                    
                    with open(temp_out_path, "rb") as file:
                        svg_data = file.read()
                        
                    st.success("Conversion Complete!")
                    st.download_button(
                        label="⬇️ Download SVG",
                        data=svg_data,
                        file_name="custom_vector.svg",
                        mime="image/svg+xml",
                        use_container_width=True
                    )
                    
                except Exception as e:
                    st.error(f"Error: {e}")
                finally:
                    if os.path.exists(temp_in_path): os.remove(temp_in_path)
                    if os.path.exists(temp_out_path): os.remove(temp_out_path)