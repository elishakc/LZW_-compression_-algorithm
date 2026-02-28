import streamlit as st
import numpy as np
from PIL import Image
import io
import time
import plotly.graph_objects as go

# Page configuration
st.set_page_config(
    page_title="LZW Compression Algorithm",
    page_icon="🎨",
    layout="wide"
)

# Custom CSS
st.markdown("""
    <style>
    .main-header {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 2rem;
        border-radius: 10px;
        color: white;
        text-align: center;
        margin-bottom: 2rem;
    }
    .algorithm-highlight {
        background-color: #fff3cd;
        border-left: 5px solid #ffc107;
        padding: 1rem;
        margin: 1rem 0;
        border-radius: 5px;
    }
    .stButton>button {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        font-weight: bold;
        border: none;
        padding: 0.5rem 2rem;
        border-radius: 5px;
        width: 100%;
    }
    </style>
""", unsafe_allow_html=True)

# Header
st.markdown("""
    <div class="main-header">
        <h1>🎨 LZW Compression Algorithm</h1>
        <p>Multimedia Project - Image Compression Analysis</p>
    </div>
""", unsafe_allow_html=True)

# ============================================================================
# LZW ALGORITHM IMPLEMENTATION
# ============================================================================
class LZWAlgorithm:
    def __init__(self):
        self.dictionary_size = 256
    
    def compress(self, data):
        dictionary = {bytes([i]): i for i in range(self.dictionary_size)}
        result = []
        
        if len(data) == 0:
            return result
        
        current = bytes([data[0]])
        next_code = self.dictionary_size
        
        for i in range(1, len(data)):
            next_byte = bytes([data[i]])
            
            if current + next_byte in dictionary:
                current = current + next_byte
            else:
                result.append(dictionary[current])
                dictionary[current + next_byte] = next_code
                next_code += 1
                current = next_byte
        
        result.append(dictionary[current])
        return result, len(dictionary)
    
    def decompress(self, codes):
        dictionary = {i: bytes([i]) for i in range(self.dictionary_size)}
        result = bytearray()
        
        if len(codes) == 0:
            return bytes(result)
        
        previous = codes[0]
        result.extend(dictionary[previous])
        next_code = self.dictionary_size
        
        for current in codes[1:]:
            if current in dictionary:
                entry = dictionary[current]
            elif current == next_code:
                entry = dictionary[previous] + dictionary[previous][:1]
            else:
                raise ValueError(f"Invalid compressed code: {current}")
            
            result.extend(entry)
            dictionary[next_code] = dictionary[previous] + entry[:1]
            next_code += 1
            previous = current
        
        return bytes(result)

# ============================================================================
# HELPER FUNCTIONS
# ============================================================================
def create_compressed_file(compressed_codes):
    """
    Create a downloadable compressed file from LZW codes
    Handles large codes by using variable byte lengths
    """
    compressed_bytes = bytearray()
    
    # First, write the number of codes (4 bytes)
    compressed_bytes.extend(len(compressed_codes).to_bytes(4, 'big'))
    
    for code in compressed_codes:
        try:
            # Try with 2 bytes first
            compressed_bytes.extend(code.to_bytes(2, 'big'))
        except OverflowError:
            # If code is too large for 2 bytes, use 4 bytes with a marker
            # First, add a special marker (0xFFFF) to indicate 4-byte code
            compressed_bytes.extend((65535).to_bytes(2, 'big'))
            # Then add the actual code in 4 bytes
            compressed_bytes.extend(code.to_bytes(4, 'big'))
    
    return bytes(compressed_bytes)
# Initialize LZW compressor
lzw = LZWAlgorithm()

# Initialize session state
if 'image' not in st.session_state:
    st.session_state.image = None
if 'image_name' not in st.session_state:
    st.session_state.image_name = None
if 'image_bytes' not in st.session_state:
    st.session_state.image_bytes = None
if 'compressed' not in st.session_state:
    st.session_state.compressed = None
if 'codes' not in st.session_state:
    st.session_state.codes = None
if 'dictionary_size' not in st.session_state:
    st.session_state.dictionary_size = None
if 'show_results' not in st.session_state:
    st.session_state.show_results = False

# Sidebar
with st.sidebar:
    st.markdown("## 📋 Project Information")
    st.markdown("---")
    st.markdown("### Algorithm Details")
    st.info("""
    **LZW (Lempel-Ziv-Welch)**
    - Created by: Terry Welch (1984)
    - Type: Lossless Compression
    - Used in: GIF, TIFF, PDF
    """)
    
    st.markdown("### 📊 Expected Results")
    st.markdown("✅ **Good:** Logos, patterns, solid colors")
    st.markdown("❌ **Poor:** Photos, gradients, noisy images")

# Main content
st.markdown("## 📤 Upload Image")

# File uploader
uploaded_file = st.file_uploader(
    "Choose an image file",
    type=['png', 'jpg', 'jpeg', 'bmp', 'gif']
)

# Test image buttons
st.markdown("### Or use test images:")
tcol1, tcol2, tcol3, tcol4 = st.columns(4)

with tcol1:
    if st.button("🔵 Simple Logo"):
        img = Image.new('RGB', (200, 200), color='red')
        st.session_state.image = img
        st.session_state.image_name = "Simple Logo"
        st.session_state.show_results = False
        st.rerun()

with tcol2:
    if st.button("⬛ Chessboard"):
        size = 200
        img = Image.new('RGB', (size, size))
        pixels = img.load()
        for i in range(size):
            for j in range(size):
                if (i // 25 + j // 25) % 2 == 0:
                    pixels[i, j] = (0, 0, 0)
                else:
                    pixels[i, j] = (255, 255, 255)
        st.session_state.image = img
        st.session_state.image_name = "Chessboard"
        st.session_state.show_results = False
        st.rerun()

with tcol3:
    if st.button("📸 Photo"):
        size = 200
        img = Image.new('RGB', (size, size))
        pixels = img.load()
        for i in range(size):
            for j in range(size):
                r = int(100 + 50 * np.sin(i/20))
                g = int(80 + 40 * np.cos(j/20))
                b = int(120 + 30 * np.sin((i+j)/30))
                pixels[i, j] = (r, g, b)
        st.session_state.image = img
        st.session_state.image_name = "Simulated Photo"
        st.session_state.show_results = False
        st.rerun()

with tcol4:
    if st.button("🌈 Gradient"):
        size = 200
        img = Image.new('RGB', (size, size))
        pixels = img.load()
        for i in range(size):
            for j in range(size):
                pixels[i, j] = (i, j, (i+j)//2)
        st.session_state.image = img
        st.session_state.image_name = "Gradient"
        st.session_state.show_results = False
        st.rerun()

# Handle uploaded file
if uploaded_file is not None:
    try:
        st.session_state.image = Image.open(uploaded_file)
        st.session_state.image_name = uploaded_file.name
        st.session_state.show_results = False
    except Exception as e:
        st.error(f"Error loading image: {e}")

# Display image if loaded
if st.session_state.image is not None:
    image = st.session_state.image
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("### 🖼️ Original Image")
        st.image(image, use_container_width=True)
        
        # Convert to bytes for size info
        img_byte_arr = io.BytesIO()
        image.save(img_byte_arr, format='PNG')
        img_bytes = img_byte_arr.getvalue()
        st.session_state.image_bytes = img_bytes
        
        st.markdown(f"""
        **Image Info:**
        - Name: {st.session_state.image_name}
        - Dimensions: {image.size[0]} x {image.size[1]}
        - File size: {len(img_bytes):,} bytes
        """)
    
    with col2:
        st.markdown("### ⚙️ Compression Controls")
        
        # COMPRESSION BUTTON - This will definitely work now
        if st.button("🚀 RUN LZW COMPRESSION", key="compress_btn", use_container_width=True):
            with st.spinner("🔄 Compressing image... Please wait..."):
                try:
                    # Get raw image data
                    raw_bytes = np.array(image).tobytes()
                    
                    # Run LZW compression
                    start = time.time()
                    codes, dict_size = lzw.compress(raw_bytes)
                    compress_time = time.time() - start
                    
                    # Calculate sizes
                    original_size = len(raw_bytes)
                    compressed_size = len(codes) * 2
                    ratio = (compressed_size / original_size) * 100
                    saved = 100 - ratio
                    
                    # Decompress to verify
                    decompress_start = time.time()
                    decompressed = lzw.decompress(codes)
                    decompress_time = time.time() - decompress_start
                    
                    # Check if lossless
                    is_lossless = (raw_bytes == decompressed)
                    
                    # Store results in session state
                    st.session_state.compressed = {
                        'original_size': original_size,
                        'compressed_size': compressed_size,
                        'ratio': ratio,
                        'saved': saved,
                        'compress_time': compress_time,
                        'decompress_time': decompress_time,
                        'is_lossless': is_lossless,
                        'num_codes': len(codes),
                        'dictionary_size': dict_size
                    }
                    st.session_state.codes = codes
                    st.session_state.show_results = True
                    
                    st.success("✅ Compression complete!")
                    
                except Exception as e:
                    st.error(f"❌ Error during compression: {str(e)}")
    
    # Show results if available
    if st.session_state.show_results and st.session_state.compressed:
        results = st.session_state.compressed
        
        st.markdown("---")
        st.markdown("## 📊 Compression Results")
        
        # Metrics in columns
        m1, m2, m3, m4 = st.columns(4)
        with m1:
            st.metric("Original Size", f"{results['original_size']:,} B")
        with m2:
            st.metric("Compressed Size", f"{results['compressed_size']:,} B")
        with m3:
            st.metric("Space Saved", f"{results['saved']:.1f}%")
        with m4:
            st.metric("Lossless", "✅ Yes" if results['is_lossless'] else "❌ No")
        
        m5, m6, m7, m8 = st.columns(4)
        with m5:
            st.metric("Compression Time", f"{results['compress_time']:.3f}s")
        with m6:
            st.metric("Dictionary Size", f"{results['dictionary_size']}")
        with m7:
            st.metric("LZW Codes", f"{results['num_codes']:,}")
        with m8:
            st.metric("Ratio", f"{results['ratio']:.1f}%")
        
        # Analysis
        st.markdown("---")
        st.markdown("### 🔍 Analysis")
        if results['saved'] > 50:
            st.success("🎉 Excellent Compression! This image has many repeating patterns.")
        elif results['saved'] > 20:
            st.info("👍 Moderate Compression. Some patterns were found.")
        else:
            st.warning("📸 Poor Compression. This is typical for photos - LZW works better on graphics with solid colors.")
        
        # Download button
        st.markdown("---")
        st.markdown("### 📥 Download")
        
        compressed_file = create_compressed_file(st.session_state.codes)
        st.download_button(
            label="💾 Download Compressed File (.lzw)",
            data=compressed_file,
            file_name=f"compressed_{st.session_state.image_name}.lzw",
            mime="application/octet-stream",
            use_container_width=True
        )
        
        # Chart
        st.markdown("### 📈 Size Comparison")
        fig = go.Figure(data=[
            go.Bar(name='Original', x=['Size'], y=[results['original_size']], 
                   marker_color='#4CAF50'),
            go.Bar(name='Compressed', x=['Size'], y=[results['compressed_size']], 
                   marker_color='#667eea')
        ])
        fig.update_layout(height=400)
        st.plotly_chart(fig, use_container_width=True)

# Footer
st.markdown("---")
st.markdown("""
<div style="text-align: center; padding: 1rem; color: #666;">
    LZW Compression Algorithm - Multimedia Project
</div>
""", unsafe_allow_html=True)