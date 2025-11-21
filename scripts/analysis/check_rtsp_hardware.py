"""
Hardware Acceleration Detection and RTSP Preset Configuration

This script:
1. Detects available hardware acceleration (NVENC/QSV/AMF)
2. Tests FFmpeg encoding capabilities
3. Recommends optimal preset for 32 concurrent streams
4. Optionally applies the recommended preset
"""

import subprocess
import os
import sys

def get_base_dir():
    """Get the base directory for the application"""
    if getattr(sys, 'frozen', False):
        base = os.getcwd()
        if '_internal' in os.listdir():
            return os.path.join(base, '_internal')
        return base
    else:
        return os.path.abspath(os.path.dirname(__file__))

FFMPEG_PATH = os.path.join(get_base_dir(), 'app/services/bin/RTSP Helpers/ffmpeg.exe')

def check_ffmpeg_exists():
    """Check if FFmpeg exists"""
    if not os.path.exists(FFMPEG_PATH):
        print(f"❌ FFmpeg not found at: {FFMPEG_PATH}")
        return False
    print(f"✅ FFmpeg found at: {FFMPEG_PATH}")
    return True

def get_ffmpeg_version():
    """Get FFmpeg version"""
    try:
        result = subprocess.run(
            [FFMPEG_PATH, '-version'],
            capture_output=True,
            text=True,
            timeout=5
        )
        version_line = result.stdout.split('\n')[0]
        print(f"\n📦 {version_line}")
        return True
    except Exception as e:
        print(f"❌ Failed to get FFmpeg version: {e}")
        return False

def check_hardware_acceleration():
    """Check available hardware acceleration methods"""
    print("\n" + "="*70)
    print("HARDWARE ACCELERATION DETECTION")
    print("="*70)
    
    support = {
        'nvenc': False,
        'qsv': False,
        'amf': False,
        'cuda': False
    }
    
    # Check hwaccels
    print("\n🔍 Checking hardware acceleration methods...")
    try:
        result = subprocess.run(
            [FFMPEG_PATH, '-hwaccels'],
            capture_output=True,
            text=True,
            timeout=5
        )
        hwaccels = result.stdout
        print(hwaccels)
        
        support['cuda'] = 'cuda' in hwaccels
        if support['cuda']:
            print("  ✅ CUDA hardware acceleration available (NVIDIA)")
        
        if 'qsv' in hwaccels:
            print("  ✅ QSV hardware acceleration available (Intel)")
        
        if 'dxva2' in hwaccels or 'd3d11va' in hwaccels:
            print("  ✅ DirectX hardware acceleration available")
            
    except Exception as e:
        print(f"  ❌ Failed to check hwaccels: {e}")
    
    # Check encoders
    print("\n🔍 Checking hardware encoders...")
    try:
        result = subprocess.run(
            [FFMPEG_PATH, '-encoders'],
            capture_output=True,
            text=True,
            timeout=5
        )
        encoders = result.stdout
        
        support['nvenc'] = 'h264_nvenc' in encoders
        support['qsv'] = 'h264_qsv' in encoders
        support['amf'] = 'h264_amf' in encoders
        
        if support['nvenc']:
            print("  ✅ NVENC encoder available (NVIDIA GPU)")
        if support['qsv']:
            print("  ✅ QSV encoder available (Intel iGPU/CPU)")
        if support['amf']:
            print("  ✅ AMF encoder available (AMD GPU)")
        
        if not any([support['nvenc'], support['qsv'], support['amf']]):
            print("  ⚠️  No hardware encoders found - will use software encoding")
            
    except Exception as e:
        print(f"  ❌ Failed to check encoders: {e}")
    
    return support

def get_recommended_preset(support):
    """Get recommended preset based on hardware"""
    print("\n" + "="*70)
    print("RECOMMENDED PRESET FOR 32 CONCURRENT STREAMS")
    print("="*70 + "\n")
    
    if support['nvenc'] and support['cuda']:
        preset = 'nvenc_32streams'
        print("🎯 RECOMMENDED: nvenc_32streams")
        print("   Hardware: NVIDIA GPU with NVENC encoder")
        print("   Settings:")
        print("     - Codec: h264_nvenc")
        print("     - Preset: p4 (balanced quality/speed)")
        print("     - Bitrate: 500 kbps per stream (16 Mbps total)")
        print("     - Resolution: 640x480")
        print("     - FPS: 15")
        print("   Expected Performance:")
        print("     - CPU Usage: 10-20% total (0.5-1% per stream)")
        print("     - GPU Usage: 30-50%")
        print("     - RAM: 4-6 GB")
        print("     - Network: 16 Mbps")
        
    elif support['qsv']:
        preset = 'qsv_32streams'
        print("🎯 RECOMMENDED: qsv_32streams")
        print("   Hardware: Intel CPU with Quick Sync Video")
        print("   Settings:")
        print("     - Codec: h264_qsv")
        print("     - Preset: veryfast")
        print("     - Bitrate: 500 kbps per stream (16 Mbps total)")
        print("     - Resolution: 640x480")
        print("     - FPS: 15")
        print("   Expected Performance:")
        print("     - CPU Usage: 15-25% total (0.5-1% per stream)")
        print("     - iGPU Usage: 40-60%")
        print("     - RAM: 4-6 GB")
        print("     - Network: 16 Mbps")
        
    else:
        preset = 'ultra_low_32streams'
        print("🎯 RECOMMENDED: ultra_low_32streams")
        print("   Hardware: Software encoding (CPU only)")
        print("   ⚠️  WARNING: This will use significant CPU resources")
        print("   Settings:")
        print("     - Codec: libx264")
        print("     - Preset: ultrafast")
        print("     - Bitrate: 400 kbps per stream (12.8 Mbps total)")
        print("     - Resolution: 640x360")
        print("     - FPS: 12")
        print("   Expected Performance:")
        print("     - CPU Usage: 60-80% total (2-3% per stream)")
        print("     - RAM: 4-6 GB")
        print("     - Network: 12.8 Mbps")
        print("\n   💡 TIP: Consider upgrading to a system with hardware acceleration")
        print("            for better performance and lower CPU usage.")
    
    return preset

def test_nvenc_encoding():
    """Test NVENC encoding with a simple command"""
    print("\n" + "="*70)
    print("TESTING NVENC ENCODING")
    print("="*70 + "\n")
    
    print("🧪 Running 5-second NVENC test...")
    print("   This will encode a test pattern to verify NVENC works correctly.\n")
    
    cmd = [
        FFMPEG_PATH,
        '-f', 'lavfi',
        '-i', 'testsrc=duration=5:size=640x480:rate=15',
        '-c:v', 'h264_nvenc',
        '-preset', 'p4',
        '-b:v', '500k',
        '-f', 'null',
        '-'
    ]
    
    try:
        result = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            timeout=10
        )
        
        if result.returncode == 0:
            print("✅ NVENC test PASSED - Hardware encoding is working correctly!")
            
            # Parse output for encoding speed
            for line in result.stderr.split('\n'):
                if 'speed=' in line:
                    print(f"   {line.strip()}")
                    break
            
            return True
        else:
            print("❌ NVENC test FAILED")
            print(f"   Error: {result.stderr[-500:]}")  # Last 500 chars
            return False
            
    except subprocess.TimeoutExpired:
        print("❌ NVENC test TIMEOUT - Encoding took too long")
        return False
    except Exception as e:
        print(f"❌ NVENC test ERROR: {e}")
        return False

def apply_preset_via_api(preset_name):
    """Apply preset via API endpoint"""
    try:
        import requests
        
        response = requests.post(
            'http://127.0.0.1:8090/api/rtsp/presets/apply',
            params={'preset_name': preset_name},
            timeout=5
        )
        
        if response.status_code == 200:
            result = response.json()
            if result.get('status') == 'success':
                print(f"\n✅ Preset '{preset_name}' applied successfully!")
                print("\n📝 Current Settings:")
                for key, value in result.get('settings', {}).items():
                    print(f"   {key}: {value}")
                return True
            else:
                print(f"\n❌ Failed to apply preset: {result.get('message')}")
                return False
        else:
            print(f"\n❌ API request failed: {response.status_code}")
            return False
            
    except requests.exceptions.ConnectionError:
        print("\n⚠️  Cannot connect to API (server not running)")
        print("   To apply the preset, start the application and run:")
        print(f"   python check_rtsp_hardware.py --apply {preset_name}")
        return False
    except Exception as e:
        print(f"\n❌ Error applying preset: {e}")
        return False

def main():
    import argparse
    
    parser = argparse.ArgumentParser(description='Check RTSP hardware acceleration and apply optimal preset')
    parser.add_argument('--apply', action='store_true', help='Apply recommended preset automatically')
    parser.add_argument('--test-nvenc', action='store_true', help='Run NVENC encoding test')
    args = parser.parse_args()
    
    print("="*70)
    print("RTSP HARDWARE ACCELERATION & PRESET CONFIGURATION")
    print("="*70)
    
    # Check FFmpeg exists
    if not check_ffmpeg_exists():
        return 1
    
    # Get FFmpeg version
    get_ffmpeg_version()
    
    # Detect hardware acceleration
    support = check_hardware_acceleration()
    
    # Get recommended preset
    recommended = get_recommended_preset(support)
    
    # Test NVENC if requested
    if args.test_nvenc and support['nvenc']:
        test_nvenc_encoding()
    
    # Apply preset if requested
    if args.apply:
        print("\n" + "="*70)
        print("APPLYING PRESET")
        print("="*70)
        apply_preset_via_api(recommended)
    else:
        print("\n" + "="*70)
        print("NEXT STEPS")
        print("="*70)
        print(f"\n1. To apply the recommended preset '{recommended}':")
        print(f"   python check_rtsp_hardware.py --apply")
        print("\n2. To test NVENC encoding (if available):")
        print(f"   python check_rtsp_hardware.py --test-nvenc")
        print("\n3. Manual configuration via API:")
        print("   GET  http://127.0.0.1:8000/api/rtsp/presets")
        print("   POST http://127.0.0.1:8000/api/rtsp/presets/apply?preset_name=nvenc_32streams")
    
    return 0

if __name__ == '__main__':
    sys.exit(main())
