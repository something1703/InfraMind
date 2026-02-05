# AWS Architecture Diagrams - Available Versions

## 📊 Two Layout Options Available

You now have **both vertical and horizontal** versions of the AWS architecture diagram!

### 1. Vertical Layout (Portrait)
**File**: `inframind_aws_architecture.png`

**Best For**:
- Documentation pages
- Technical reports
- Detailed architecture reviews
- Printing on standard paper

**Layout**: Top-to-bottom flow
- Data Plane at top
- Control Plane in middle
- Learning Plane below
- Governance Plane at bottom

**Advantages**:
- More vertical space for detailed labels
- Natural reading flow (top to bottom)
- Better for scrolling documents

---

### 2. Horizontal Layout (Landscape) ✨ NEW
**File**: `inframind_aws_architecture_horizontal.png`

**Best For**:
- PowerPoint/Keynote presentations
- Wide-screen displays
- Conference presentations
- Dashboard views

**Layout**: Left-to-right flow
- Data Plane on left
- Control Plane in center
- Learning Plane on bottom
- Governance Plane on top

**Advantages**:
- Optimized for 16:9 aspect ratio
- Better for wide-screen projectors
- Fits standard presentation slides
- More compact for slides

---

## Quick Comparison

| Feature | Vertical | Horizontal |
|---------|----------|------------|
| **Orientation** | Portrait (TB) | Landscape (LR) |
| **Best For** | Documents, reports | Presentations, slides |
| **Aspect Ratio** | Taller | Wider (16:9 friendly) |
| **Reading Flow** | Top → Bottom | Left → Right |
| **Slide Fit** | Requires scrolling | Fits one slide |
| **Detail Level** | More space for labels | Compact labels |

## When to Use Each

### Use Vertical Version When:
- ✅ Creating technical documentation
- ✅ Writing architecture review documents
- ✅ Printing on standard paper
- ✅ Need more vertical space for details
- ✅ Embedding in blog posts or articles

### Use Horizontal Version When:
- ✅ Creating PowerPoint presentations
- ✅ Presenting on wide-screen displays
- ✅ Need to fit on one slide
- ✅ Optimizing for 16:9 projectors
- ✅ Creating dashboard views

## Both Versions Include

✅ Clear EventBridge → Step Functions trigger (bold blue arrow)  
✅ Strengthened governance gating (orange dashed arrows)  
✅ Renamed data plane label (Prototype: Lambda/ECS Sample Workload)  
✅ Clean action/rollback arrows (red bold with auto-rollback label)  
✅ All AWS services with official icons  
✅ Multi-point safety enforcement  
✅ RAG learning loop  
✅ Explicit Governance Validator component  

## Regenerating Diagrams

### Vertical Version
```bash
$env:Path += ";C:\Program Files\Graphviz\bin"
uvx --with diagrams --with graphviz python generate_aws_diagram_simple.py
```

### Horizontal Version
```bash
$env:Path += ";C:\Program Files\Graphviz\bin"
uvx --with diagrams --with graphviz python generate_aws_diagram_horizontal.py
```

## File Sizes

Both diagrams are high-resolution PNG files suitable for:
- Projection at conferences
- Printing at poster size
- Embedding in presentations
- Including in documentation

## Recommendation

**For Hackathon Submission**:
- Use **horizontal version** for your presentation slides
- Use **vertical version** for your technical documentation
- Include both in your submission package

**For Demo Day**:
- Use **horizontal version** on the projector
- Have **vertical version** ready for detailed Q&A

---

**Generated**: January 25, 2026  
**Tool**: Python diagrams library + Graphviz  
**Status**: Both versions ready for hackathon submission ✅

## Additional Formats

Don't forget you also have **Mermaid diagrams** in `architecture-diagram.md`:
- Three comprehensive diagrams (high-level, sequence, flow)
- Text-based and version-controllable
- Can be rendered in GitHub, GitLab, VS Code
- Exportable to PNG/SVG via [Mermaid Live Editor](https://mermaid.live)

---

**Total Diagram Options**: 5 diagrams across 3 formats
1. PNG Vertical (high-res AWS icons)
2. PNG Horizontal (high-res AWS icons) ✨ NEW
3. Mermaid High-Level (text-based)
4. Mermaid Sequence (text-based)
5. Mermaid Flow (text-based)

**You're fully equipped for any presentation scenario!** 🚀
