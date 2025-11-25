"""
AI-Powered Diagram Generation for POS-Sim-UI Wiki
Uses: Mermaid, Graphviz, and Python diagram libraries
"""

import os
from pathlib import Path

# Create diagrams directory
diagrams_dir = Path('images/diagrams')
diagrams_dir.mkdir(parents=True, exist_ok=True)


def generate_mermaid_diagrams():
    """Generate Mermaid diagram definitions (can be rendered to images)"""
    
    diagrams = {}
    
    # 1. Architecture Diagram
    diagrams['architecture'] = """
graph TB
    subgraph "Presentation Layer"
        UI[Web UI<br/>Jinja2 + Bootstrap 5]
        JS[JavaScript<br/>AJAX/Fetch API]
    end
    
    subgraph "Application Layer"
        API[FastAPI REST API]
        Auth[JWT Authentication]
        Service[Business Logic Services]
        BG[Background Tasks<br/>APScheduler]
    end
    
    subgraph "Data Layer"
        DB[(SQLite/PostgreSQL<br/>Database)]
        Files[File Storage<br/>Videos, Configs]
    end
    
    subgraph "External Services"
        RTSP[MediaMTX<br/>RTSP Server]
        FFmpeg[FFmpeg<br/>Video Encoding]
    end
    
    UI --> API
    JS --> API
    API --> Auth
    API --> Service
    Service --> DB
    Service --> Files
    Service --> BG
    API --> RTSP
    RTSP --> FFmpeg
    
    style UI fill:#667eea
    style API fill:#764ba2
    style DB fill:#f093fb
    style RTSP fill:#4facfe
"""

    # 2. Authentication Flow
    diagrams['auth_flow'] = """
sequenceDiagram
    participant User
    participant Browser
    participant API
    participant Auth
    participant DB
    
    User->>Browser: Enter credentials
    Browser->>API: POST /api/auth/login
    API->>Auth: Validate credentials
    Auth->>DB: Query user
    DB-->>Auth: User data
    Auth->>Auth: Verify password (bcrypt)
    Auth-->>API: Generate JWT token
    API-->>Browser: Set httpOnly cookie
    Browser-->>User: Redirect to dashboard
    
    User->>Browser: Access protected page
    Browser->>API: Request with JWT cookie
    API->>Auth: Validate token
    Auth-->>API: User context
    API-->>Browser: Authorized content
    Browser-->>User: Display page
"""

    # 3. Transaction Generation Flow
    diagrams['transaction_flow'] = """
graph LR
    A[User Config] -->|TPS Rate| B[APScheduler]
    B -->|Interval Job| C[Transaction Service]
    C -->|Fetch Items| D[Product Catalog]
    D -->|Random Selection| E[Transaction Builder]
    E -->|Format| F{Output Format}
    F -->|TEXT| G[Text Formatter]
    F -->|JSON| H[JSON Formatter]
    F -->|XML| I[XML Formatter]
    G --> J[Network Service]
    H --> J
    I --> J
    J -->|TCP/UDP| K[External System]
    J -->|Log| L[(Database)]
    
    style A fill:#e3f2fd
    style C fill:#bbdefb
    style J fill:#90caf9
    style K fill:#64b5f6
"""

    # 4. RTSP Streaming Architecture
    diagrams['rtsp_architecture'] = """
graph TB
    subgraph "Video Sources"
        V1[MP4 Video Files]
        V2[Video Library]
    end
    
    subgraph "Encoding Layer"
        FF[FFmpeg Encoder]
        HW{Hardware<br/>Acceleration}
        HW -->|NVIDIA| NVENC[NVENC]
        HW -->|Intel| QSV[QuickSync]
        HW -->|AMD| AMF[AMF]
        HW -->|None| SW[Software]
    end
    
    subgraph "Streaming Server"
        MTX[MediaMTX<br/>RTSP Server]
        Port[Port 8554]
    end
    
    subgraph "Clients"
        Web[Web Browser<br/>HLS Player]
        VLC[VLC Player<br/>RTSP Client]
        Custom[Custom Client]
    end
    
    V1 --> FF
    V2 --> FF
    FF --> HW
    NVENC --> MTX
    QSV --> MTX
    AMF --> MTX
    SW --> MTX
    MTX --> Port
    Port --> Web
    Port --> VLC
    Port --> Custom
    
    style MTX fill:#4facfe
    style FF fill:#00f2fe
    style Web fill:#43e97b
"""

    # 5. System Components
    diagrams['system_components'] = """
graph TB
    subgraph "POS-Sim-UI Application"
        Main[Main Application<br/>FastAPI]
        
        subgraph "Core Modules"
            Trans[Transaction Module]
            Video[Video Module]
            Auth[Auth Module]
            Analytics[Analytics Module]
        end
        
        subgraph "Services"
            TransSvc[Transaction Service]
            VideoSvc[Video Service]
            AuthSvc[Auth Service]
            AnalyticsSvc[Analytics Service]
        end
        
        subgraph "Data Access"
            ORM[SQLAlchemy ORM]
            FileIO[File I/O]
        end
    end
    
    Main --> Trans
    Main --> Video
    Main --> Auth
    Main --> Analytics
    
    Trans --> TransSvc
    Video --> VideoSvc
    Auth --> AuthSvc
    Analytics --> AnalyticsSvc
    
    TransSvc --> ORM
    VideoSvc --> FileIO
    AuthSvc --> ORM
    AnalyticsSvc --> ORM
    
    style Main fill:#667eea
    style ORM fill:#764ba2
"""

    # 6. Network Topology
    diagrams['network_topology'] = """
graph TB
    subgraph "Client Network"
        C1[Browser Client 1]
        C2[Browser Client 2]
        C3[VLC Client]
    end
    
    subgraph "Application Server"
        Web[Web Server<br/>Port 8090]
        RTSP[RTSP Server<br/>Port 8554]
        API[API Server<br/>Port 8888]
    end
    
    subgraph "Data Storage"
        DB[(Database)]
        Videos[Video Storage]
        Logs[Log Files]
    end
    
    subgraph "External Systems"
        Target[Target POS System<br/>Port 1003]
    end
    
    C1 -->|HTTP| Web
    C2 -->|HTTP| Web
    C3 -->|RTSP| RTSP
    
    Web --> DB
    Web --> Videos
    Web --> Logs
    RTSP --> Videos
    
    Web -->|Transactions| Target
    
    style Web fill:#4facfe
    style RTSP fill:#00f2fe
    style DB fill:#43e97b
"""

    # Save all diagrams
    for name, content in diagrams.items():
        output_file = diagrams_dir / f'{name}.mmd'
        with open(output_file, 'w', encoding='utf-8') as f:
            f.write(content.strip())
        print(f"✓ Generated: {output_file}")
    
    print(f"\n✅ Generated {len(diagrams)} Mermaid diagrams!")
    print("\nTo convert to images:")
    print("1. Install Mermaid CLI: npm install -g @mermaid-js/mermaid-cli")
    print("2. Convert: mmdc -i diagram.mmd -o diagram.png")
    print("\nOr use online editor: https://mermaid.live/")


def generate_html_with_mermaid():
    """Generate HTML files that render Mermaid diagrams in browser"""
    
    html_template = """<!DOCTYPE html>
<html>
<head>
    <meta charset="UTF-8">
    <title>{title}</title>
    <script src="https://cdn.jsdelivr.net/npm/mermaid/dist/mermaid.min.js"></script>
    <script>mermaid.initialize({{ startOnLoad: true, theme: 'default' }});</script>
    <style>
        body {{ font-family: Arial, sans-serif; padding: 20px; }}
        h1 {{ color: #1a73e8; }}
        .mermaid {{ background: white; padding: 20px; border-radius: 8px; box-shadow: 0 2px 8px rgba(0,0,0,0.1); }}
    </style>
</head>
<body>
    <h1>{title}</h1>
    <div class="mermaid">
{diagram}
    </div>
</body>
</html>"""
    
    diagrams = {
        'architecture': ('System Architecture', generate_mermaid_diagrams.__doc__),
        'auth_flow': ('Authentication Flow', ''),
        'transaction_flow': ('Transaction Data Flow', ''),
        'rtsp_architecture': ('RTSP Streaming Architecture', ''),
        'system_components': ('System Components', ''),
        'network_topology': ('Network Topology', ''),
    }
    
    # Read mermaid files and create HTML versions
    for name in diagrams.keys():
        mmd_file = diagrams_dir / f'{name}.mmd'
        if mmd_file.exists():
            with open(mmd_file, 'r', encoding='utf-8') as f:
                diagram_content = f.read()
            
            html_content = html_template.format(
                title=diagrams[name][0],
                diagram=diagram_content
            )
            
            html_file = diagrams_dir / f'{name}.html'
            with open(html_file, 'w', encoding='utf-8') as f:
                f.write(html_content)
            print(f"✓ Generated HTML: {html_file}")
    
    print("\n✅ HTML diagram viewers generated!")
    print("Open the .html files in your browser to view the diagrams")
    print("Right-click and 'Save image as...' to save as PNG")


def generate_python_diagrams():
    """Generate diagrams using Python libraries (diagrams package)"""
    try:
        from diagrams import Diagram, Cluster, Edge
        from diagrams.onprem.compute import Server
        from diagrams.onprem.database import PostgreSQL, SQLite
        from diagrams.onprem.network import Nginx
        from diagrams.programming.language import Python
        from diagrams.programming.framework import FastAPI
        
        # High-level architecture
        with Diagram("POS-Sim-UI Architecture", filename=str(diagrams_dir / "architecture_python"), show=False):
            with Cluster("Client Layer"):
                clients = [Server("Browser 1"), Server("Browser 2")]
            
            with Cluster("Application Layer"):
                api = FastAPI("FastAPI App")
            
            with Cluster("Data Layer"):
                db = SQLite("Database")
            
            with Cluster("Video Layer"):
                rtsp = Server("MediaMTX RTSP")
            
            for client in clients:
                client >> Edge(label="HTTP") >> api
            
            api >> Edge(label="SQL") >> db
            api >> Edge(label="Stream Control") >> rtsp
        
        print("✓ Generated: architecture_python.png")
        print("\n✅ Python diagrams generated!")
        
    except ImportError:
        print("⚠️  'diagrams' package not installed")
        print("   Install: pip install diagrams")
        print("   Also requires: Graphviz (https://graphviz.org/download/)")


def create_readme():
    """Create README for diagrams"""
    readme_content = """# POS-Sim-UI Diagrams

This directory contains architecture and flow diagrams for the POS-Sim-UI project.

## Available Diagrams

1. **architecture.mmd** - High-level system architecture
2. **auth_flow.mmd** - Authentication flow sequence diagram
3. **transaction_flow.mmd** - Transaction generation data flow
4. **rtsp_architecture.mmd** - RTSP video streaming architecture
5. **system_components.mmd** - Internal component structure
6. **network_topology.mmd** - Network layout and connections

## Viewing Diagrams

### Option 1: Browser (Easiest)
Open the corresponding `.html` file in your browser:
- architecture.html
- auth_flow.html
- transaction_flow.html
- etc.

### Option 2: Mermaid Live Editor
1. Copy content from `.mmd` file
2. Paste into https://mermaid.live/
3. Export as PNG/SVG

### Option 3: Command Line
```bash
# Install Mermaid CLI
npm install -g @mermaid-js/mermaid-cli

# Convert to PNG
mmdc -i architecture.mmd -o architecture.png

# Convert all at once (PowerShell)
Get-ChildItem *.mmd | ForEach-Object { mmdc -i $_.Name -o "$($_.BaseName).png" }
```

### Option 4: VS Code Extension
1. Install "Markdown Preview Mermaid Support" extension
2. Create a markdown file with mermaid code block
3. Preview will render the diagram

## Embedding in Wiki

Once you have PNG files, use this HTML in your wiki pages:

```html
<img src="images/diagrams/architecture.png" 
     alt="System Architecture" 
     style="max-width: 100%; border-radius: 8px; box-shadow: 0 4px 12px rgba(0,0,0,0.15);">
```

## Editing Diagrams

The `.mmd` files use Mermaid syntax. Edit them with any text editor.

### Mermaid Syntax Resources:
- Documentation: https://mermaid.js.org/
- Examples: https://mermaid.js.org/syntax/examples.html
- Live Editor: https://mermaid.live/

## File Formats

- `.mmd` - Mermaid source files (text-based, editable)
- `.html` - Standalone HTML viewers with embedded diagrams
- `.png` - Exported images (create these from .mmd files)
"""
    
    readme_path = diagrams_dir / 'README.md'
    with open(readme_path, 'w', encoding='utf-8') as f:
        f.write(readme_content)
    print(f"✓ Generated: {readme_path}")


if __name__ == '__main__':
    print("POS-Sim-UI Diagram Generator")
    print("=" * 50)
    print("\nGenerating diagrams...\n")
    
    # Generate Mermaid diagrams
    generate_mermaid_diagrams()
    print()
    
    # Generate HTML viewers
    generate_html_with_mermaid()
    print()
    
    # Try to generate Python diagrams
    # generate_python_diagrams()
    # print()
    
    # Create README
    create_readme()
    
    print("\n" + "=" * 50)
    print("✅ All diagrams generated successfully!")
    print(f"\nLocation: {diagrams_dir.absolute()}")
    print("\nNext steps:")
    print("1. Open .html files in browser to view diagrams")
    print("2. Right-click and save as PNG")
    print("3. Or use Mermaid CLI to convert: mmdc -i diagram.mmd -o diagram.png")
    print("4. Copy PNG files to wiki/images/ directory")
