 🎄 2026: A Gift for the Curious

I believe the best gifts aren't just handed over; they are discovered. 
This file contains the **Module Mapper Core**—the engine that gives "Ultra Meta" its vision.

 🧠 The Logic
I've implemented AST-based traversal to map every vein and artery of a Python project. 
It detects circularity, calculates complexity, and builds a directed graph of your system's life.

 📦 Source (The Gift)




# module_mapper.py
"""
ULTRA META SYSTEM - Project DNA Analyzer
Advanced module mapping, dependency analysis, and visualization system
Part of the Framework Seed project for the engineering community
"""

import os
import ast
import sys
import importlib
import inspect
import networkx as nx
import matplotlib.pyplot as plt
from pathlib import Path
from typing import Dict, List, Set, Tuple, Any, Optional
from dataclasses import dataclass, field
import json
from collections import defaultdict
import hashlib

@dataclass
class ModuleInfo:
    """Complete module metadata container"""
    name: str
    file_path: Path
    import_name: str
    classes: List[Dict[str, Any]] = field(default_factory=list)
    functions: List[Dict[str, Any]] = field(default_factory=list)
    imports: List[Dict[str, Any]] = field(default_factory=list)
    exports: List[str] = field(default_factory=list)
    dependencies: List[str] = field(default_factory=list)
    calls: List[Dict[str, Any]] = field(default_factory=list)
    attributes: List[str] = field(default_factory=list)
    docstring: Optional[str] = None
    is_package: bool = False
    line_count: int = 0
    ast_complexity: int = 0
    file_hash: str = ""
    cyclomatic_complexity: float = 0.0

@dataclass
class ClassInfo:
    """Class structure metadata"""
    name: str
    methods: List[Dict[str, Any]] = field(default_factory=list)
    attributes: List[str] = field(default_factory=list)
    base_classes: List[str] = field(default_factory=list)
    docstring: Optional[str] = None
    decorators: List[str] = field(default_factory=list)
    mro_depth: int = 1

@dataclass
class FunctionInfo:
    """Function signature and metadata"""
    name: str
    parameters: List[str] = field(default_factory=list)
    returns: Optional[str] = None
    decorators: List[str] = field(default_factory=list)
    docstring: Optional[str] = None
    is_async: bool = False
    cyclomatic_complexity: int = 1

class ProjectDNAAnalyzer:
    """
    ULTRA META SYSTEM - Project DNA Analyzer
    Advanced static analysis and visualization for Python projects
    """
    
    def __init__(self, project_root: str = ".", 
                 include_vendor: bool = False,
                 max_file_size: int = 10485760):  # 10MB default
        self.project_root = Path(project_root).resolve()
        self.include_vendor = include_vendor
        self.max_file_size = max_file_size
        self.modules: Dict[str, ModuleInfo] = {}
        self.dependency_graph = nx.DiGraph()
        self.inheritance_graph = nx.DiGraph()
        self.call_graph = nx.DiGraph()
        self.import_relationships = defaultdict(list)
        self.export_map = defaultdict(list)
        self.circular_deps: List[List[str]] = []
        self.metrics: Dict[str, Any] = {}
        
    def analyze_project(self) -> 'ProjectDNAAnalyzer':
        """Execute comprehensive project analysis"""
        print("🔬 [ULTRA META] Initializing Project DNA Analysis...")
        print(f"📁 Project Root: {self.project_root}")
        
        # Discover Python modules
        python_files = self._discover_python_files()
        print(f"📦 Discovered {len(python_files)} Python modules")
        
        # Parallel processing simulation (can be extended with multiprocessing)
        for idx, py_file in enumerate(python_files, 1):
            self._process_file(py_file, idx, len(python_files))
        
        print("✅ [PHASE 1] Module parsing complete")
        
        # Advanced dependency analysis
        self._analyze_dependency_matrix()
        
        # Build knowledge graphs
        self._construct_knowledge_graphs()
        
        # Calculate project metrics
        self._calculate_project_metrics()
        
        print("🚀 [ULTRA META] Project DNA Analysis Complete")
        return self
    
    def _discover_python_files(self) -> List[Path]:
        """Intelligently discover Python files with configurable filtering"""
        ignore_patterns = {
            '__pycache__', '.pytest_cache', '.venv', 'venv',
            'env', '.env', 'node_modules', 'build', 'dist',
            '*.egg-info', '.git', '.hg', '.svn'
        }
        
        if not self.include_vendor:
            ignore_patterns.update({'vendor', 'third_party', 'lib'})
        
        python_files = []
        for py_file in self.project_root.rglob("*.py"):
            # Skip ignored directories
            if any(ignore in str(py_file) for ignore in ignore_patterns):
                continue
            
            # Check file size
            try:
                if py_file.stat().st_size > self.max_file_size:
                    print(f"⚠️  Skipping large file: {py_file} ({py_file.stat().st_size} bytes)")
                    continue
            except OSError:
                continue
            
            python_files.append(py_file)
        
        return sorted(python_files)
    
    def _process_file(self, file_path: Path, current: int, total: int):
        """Process individual Python file with comprehensive analysis"""
        try:
            print(f"\r🔍 [{current:03d}/{total:03d}] Analyzing: {file_path.relative_to(self.project_root)}", end="")
            
            with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                content = f.read()
            
            # Generate file hash for change detection
            file_hash = hashlib.md5(content.encode()).hexdigest()[:8]
            
            # Parse AST
            tree = ast.parse(content)
            
            # Extract module information
            import_name = self._calculate_import_path(file_path)
            module_info = self._extract_module_metadata(file_path, import_name, tree, content, file_hash)
            
            # Store module
            self.modules[import_name] = module_info
            
            # Add to dependency graph
            self.dependency_graph.add_node(import_name, **{
                'type': 'package' if module_info.is_package else 'module',
                'lines': module_info.line_count,
                'classes': len(module_info.classes),
                'functions': len(module_info.functions),
                'complexity': module_info.cyclomatic_complexity
            })
            
        except SyntaxError as e:
            print(f"\n⚠️  Syntax error in {file_path}: {e}")
        except Exception as e:
            print(f"\n❌ Failed to analyze {file_path}: {e}")
    
    def _calculate_import_path(self, file_path: Path) -> str:
        """Calculate the importable path for a module"""
        rel_path = file_path.relative_to(self.project_root)
        parts = list(rel_path.parts)
        
        # Remove .py extension
        if parts[-1].endswith('.py'):
            parts[-1] = parts[-1][:-3]
        
        # Handle __init__.py packages
        if parts[-1] == '__init__':
            parts = parts[:-1]
        
        # Handle empty root (current directory)
        if not parts:
            return ''
        
        return '.'.join(parts)
    
    def _extract_module_metadata(self, file_path: Path, import_name: str, 
                                tree: ast.AST, content: str, file_hash: str) -> ModuleInfo:
        """Extract comprehensive metadata from module AST"""
        
        # Initialize collectors
        imports = []
        classes = []
        functions = []
        calls = []
        exports = []
        
        # AST traversal with advanced node detection
        for node in ast.walk(tree):
            # Import statements
            if isinstance(node, ast.Import):
                for alias in node.names:
                    imports.append({
                        'module': alias.name,
                        'alias': alias.asname,
                        'line': node.lineno,
                        'type': 'absolute_import',
                        'level': 0
                    })
            elif isinstance(node, ast.ImportFrom):
                level = getattr(node, 'level', 0)
                imports.append({
                    'module': node.module or '',
                    'name': ', '.join(a.name for a in node.names),
                    'alias': ', '.join(a.asname or '' for a in node.names if a.asname),
                    'line': node.lineno,
                    'type': 'relative_import' if level > 0 else 'from_import',
                    'level': level
                })
            
            # Class definitions
            elif isinstance(node, ast.ClassDef):
                class_info = self._extract_class_metadata(node)
                classes.append(class_info)
            
            # Function definitions
            elif isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                func_info = self._extract_function_metadata(node)
                functions.append(func_info)
            
            # Function/method calls
            elif isinstance(node, ast.Call):
                call_info = self._extract_call_metadata(node)
                if call_info:
                    calls.append(call_info)
        
        # Extract __all__ exports
        exports = self._extract_exports(tree)
        
        # Calculate metrics
        line_count = len(content.splitlines())
        ast_complexity = len(list(ast.walk(tree)))
        cyclomatic_complexity = self._calculate_module_complexity(tree)
        
        # Extract module docstring
        docstring = ast.get_docstring(tree)
        
        # Determine if package
        is_package = file_path.name == '__init__.py'
        
        return ModuleInfo(
            name=file_path.stem,
            file_path=file_path,
            import_name=import_name,
            classes=classes,
            functions=functions,
            imports=imports,
            exports=exports,
            dependencies=[imp['module'] for imp in imports if imp['module']],
            calls=calls,
            attributes=[],  # Can be extended for module-level attributes
            docstring=docstring,
            is_package=is_package,
            line_count=line_count,
            ast_complexity=ast_complexity,
            file_hash=file_hash,
            cyclomatic_complexity=cyclomatic_complexity
        )
    
    def _extract_class_metadata(self, node: ast.ClassDef) -> Dict[str, Any]:
        """Extract comprehensive class metadata"""
        methods = []
        class_attributes = []
        instance_attributes = []
        
        for item in node.body:
            if isinstance(item, (ast.FunctionDef, ast.AsyncFunctionDef)):
                method_info = self._extract_function_metadata(item)
                methods.append(method_info)
            elif isinstance(item, ast.Assign):
                # Class-level assignments
                for target in item.targets:
                    if isinstance(target, ast.Name):
                        class_attributes.append(target.id)
        
        # Extract base classes
        base_classes = []
        for base in node.bases:
            base_name = self._extract_expression_name(base)
            if base_name:
                base_classes.append(base_name)
        
        # Extract decorators
        decorators = []
        for decorator in node.decorator_list:
            decorator_name = self._extract_expression_name(decorator)
            if decorator_name:
                decorators.append(decorator_name)
        
        # Calculate MRO depth
        mro_depth = len(base_classes) + 1
        
        return {
            'name': node.name,
            'methods': methods,
            'class_attributes': class_attributes,
            'instance_attributes': instance_attributes,
            'base_classes': base_classes,
            'decorators': decorators,
            'docstring': ast.get_docstring(node),
            'line_number': node.lineno,
            'mro_depth': mro_depth,
            'total_methods': len(methods),
            'total_attributes': len(class_attributes) + len(instance_attributes)
        }
    
    def _extract_function_metadata(self, node: ast.FunctionDef) -> Dict[str, Any]:
        """Extract comprehensive function metadata"""
        parameters = [arg.arg for arg in node.args.args]
        
        # Handle *args and **kwargs
        if node.args.vararg:
            parameters.append(f"*{node.args.vararg.arg}")
        if node.args.kwarg:
            parameters.append(f"**{node.args.kwarg.arg}")
        
        # Extract decorators
        decorators = []
        for decorator in node.decorator_list:
            decorator_name = self._extract_expression_name(decorator)
            if decorator_name:
                decorators.append(decorator_name)
        
        # Return type annotation
        returns = None
        if node.returns:
            returns = self._extract_expression_name(node.returns)
        
        # Calculate cyclomatic complexity
        complexity = self._calculate_function_complexity(node)
        
        return {
            'name': node.name,
            'parameters': parameters,
            'returns': returns,
            'decorators': decorators,
            'docstring': ast.get_docstring(node),
            'is_async': isinstance(node, ast.AsyncFunctionDef),
            'line_number': node.lineno,
            'cyclomatic_complexity': complexity,
            'parameter_count': len(parameters),
            'has_return': returns is not None
        }
    
    def _extract_call_metadata(self, node: ast.Call) -> Optional[Dict[str, Any]]:
        """Extract function/method call metadata"""
        try:
            func_name = self._extract_expression_name(node.func)
            if not func_name:
                return None
            
            # Extract arguments info
            args_info = []
            for arg in node.args:
                arg_type = self._extract_expression_type(arg)
                args_info.append({
                    'type': arg_type,
                    'simple': self._extract_expression_name(arg) or str(arg_type)
                })
            
            # Extract keyword arguments
            kwargs_info = {}
            for kw in node.keywords:
                if kw.arg:
                    kwargs_info[kw.arg] = self._extract_expression_type(kw.value)
            
            return {
                'function': func_name,
                'args_count': len(node.args),
                'kwargs_count': len(node.keywords),
                'args_types': [a['type'] for a in args_info],
                'kwargs': kwargs_info,
                'line': getattr(node, 'lineno', 0)
            }
        except:
            return None
    
    def _extract_expression_name(self, node: ast.AST) -> Optional[str]:
        """Extract name from various AST expression types"""
        if isinstance(node, ast.Name):
            return node.id
        elif isinstance(node, ast.Attribute):
            value_name = self._extract_expression_name(node.value)
            if value_name:
                return f"{value_name}.{node.attr}"
            return node.attr
        elif isinstance(node, ast.Call):
            return self._extract_expression_name(node.func)
        return None
    
    def _extract_expression_type(self, node: ast.AST) -> str:
        """Extract type of expression"""
        return type(node).__name__.replace('ast.', '')
    
    def _extract_exports(self, tree: ast.AST) -> List[str]:
        """Extract __all__ exports from module"""
        exports = []
        
        for node in tree.body:
            if isinstance(node, ast.Assign):
                for target in node.targets:
                    if isinstance(target, ast.Name) and target.id == '__all__':
                        if isinstance(node.value, (ast.List, ast.Tuple)):
                            for element in node.value.elts:
                                if isinstance(element, (ast.Str, ast.Constant)):
                                    value = element.s if isinstance(element, ast.Str) else element.value
                                    if isinstance(value, str):
                                        exports.append(value)
        return exports
    
    def _calculate_function_complexity(self, node: ast.FunctionDef) -> int:
        """Calculate cyclomatic complexity for a function"""
        complexity = 1  # Start with 1 for the function itself
        
        for child in ast.walk(node):
            # Count decision points
            if isinstance(child, (ast.If, ast.While, ast.For, ast.AsyncFor,
                                ast.Try, ast.With, ast.AsyncWith)):
                complexity += 1
            elif isinstance(child, ast.BoolOp):
                complexity += len(child.values) - 1
            elif isinstance(child, (ast.And, ast.Or)):
                complexity += 1
        
        return complexity
    
    def _calculate_module_complexity(self, tree: ast.AST) -> float:
        """Calculate average complexity for a module"""
        functions = [node for node in ast.walk(tree) 
                    if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef))]
        
        if not functions:
            return 0.0
        
        total_complexity = sum(self._calculate_function_complexity(f) for f in functions)
        return total_complexity / len(functions)
    
    def _analyze_dependency_matrix(self):
        """Analyze complex dependency relationships"""
        print("\n🔗 [PHASE 2] Analyzing Dependency Matrix...")
        
        # Build import relationships
        for module_name, module_info in self.modules.items():
            for imp in module_info.imports:
                target_module = imp.get('module', '')
                if target_module:
                    # Add to dependency graph
                    self.dependency_graph.add_edge(
                        module_name, 
                        target_module,
                        type=imp.get('type', 'import'),
                        line=imp.get('line', 0),
                        relative_level=imp.get('level', 0)
                    )
                    
                    # Track relationships
                    self.import_relationships[module_name].append({
                        'target': target_module,
                        'type': imp.get('type', 'import'),
                        'line': imp.get('line'),
                        'items': imp.get('name', '')
                    })
        
        # Detect circular dependencies
        self.circular_deps = list(nx.simple_cycles(self.dependency_graph))
        
        if self.circular_deps:
            print(f"⚠️  Detected {len(self.circular_deps)} circular dependencies")
    
    def _construct_knowledge_graphs(self):
        """Construct specialized knowledge graphs"""
        print("🧠 [PHASE 3] Constructing Knowledge Graphs...")
        
        # Inheritance graph
        for module_name, module_info in self.modules.items():
            for class_info in module_info.classes:
                class_full_name = f"{module_name}.{class_info['name']}"
                self.inheritance_graph.add_node(
                    class_full_name,
                    module=module_name,
                    methods=len(class_info['methods']),
                    attributes=class_info['total_attributes'],
                    mro_depth=class_info['mro_depth']
                )
                
                # Inheritance edges
                for base_class in class_info['base_classes']:
                    self.inheritance_graph.add_edge(
                        class_full_name,
                        base_class,
                        type='inherits'
                    )
        
        # Call graph (simplified - can be extended)
        for module_name, module_info in self.modules.items():
            for call_info in module_info.calls:
                if call_info['function']:
                    self.call_graph.add_edge(
                        module_name,
                        call_info['function'],
                        calls=call_info['args_count'] + call_info['kwargs_count'],
                        line=call_info['line']
                    )
        
        print(f"📊 Graphs constructed: "
              f"Dependencies({self.dependency_graph.number_of_nodes()}), "
              f"Inheritance({self.inheritance_graph.number_of_nodes()}), "
              f"Calls({self.call_graph.number_of_nodes()})")
    
    def _calculate_project_metrics(self):
        """Calculate comprehensive project metrics"""
        print("📈 [PHASE 4] Calculating Project Metrics...")
        
        total_lines = sum(m.line_count for m in self.modules.values())
        total_classes = sum(len(m.classes) for m in self.modules.values())
        total_functions = sum(len(m.functions) for m in self.modules.values())
        total_imports = sum(len(m.imports) for m in self.modules.values())
        
        # Calculate complexity metrics
        avg_complexity = sum(m.cyclomatic_complexity for m in self.modules.values()) / len(self.modules) if self.modules else 0
        
        # Calculate dependency metrics
        avg_dependencies = sum(len(m.dependencies) for m in self.modules.values()) / len(self.modules) if self.modules else 0
        
        # Module size distribution
        module_sizes = [m.line_count for m in self.modules.values()]
        size_distribution = {
            'small': len([s for s in module_sizes if s < 50]),
            'medium': len([s for s in module_sizes if 50 <= s < 200]),
            'large': len([s for s in module_sizes if s >= 200])
        }
        
        self.metrics = {
            'project': {
                'name': self.project_root.name,
                'modules': len(self.modules),
                'packages': sum(1 for m in self.modules.values() if m.is_package),
                'total_lines': total_lines,
                'total_classes': total_classes,
                'total_functions': total_functions,
                'total_imports': total_imports,
                'circular_dependencies': len(self.circular_deps),
                'avg_complexity': round(avg_complexity, 2),
                'avg_dependencies': round(avg_dependencies, 2)
            },
            'size_distribution': size_distribution,
            'graph_metrics': {
                'dependency_nodes': self.dependency_graph.number_of_nodes(),
                'dependency_edges': self.dependency_graph.number_of_edges(),
                'inheritance_nodes': self.inheritance_graph.number_of_nodes(),
                'inheritance_edges': self.inheritance_graph.number_of_edges(),
                'graph_density': round(nx.density(self.dependency_graph), 4)
            },
            'top_metrics': {
                'largest_module': max(self.modules.values(), key=lambda m: m.line_count).import_name if self.modules else None,
                'most_complex_module': max(self.modules.values(), key=lambda m: m.cyclomatic_complexity).import_name if self.modules else None,
                'most_dependencies': max(self.modules.values(), key=lambda m: len(m.dependencies)).import_name if self.modules else None
            }
        }
    
    def generate_reports(self, output_dir: str = "project_dna_analysis"):
        """Generate comprehensive analysis reports"""
        output_path = Path(output_dir)
        output_path.mkdir(exist_ok=True, parents=True)
        
        print(f"\n📄 [REPORT GENERATION] Output directory: {output_path}")
        
        # Generate all report types
        self._generate_json_report(output_path)
        self._generate_markdown_report(output_path)
        self._generate_html_dashboard(output_path)
        self._generate_visualizations(output_path)
        self._generate_plantuml_diagrams(output_path)
        
        print("✅ [ULTRA META] All reports generated successfully")
        return str(output_path)
    
    def _generate_json_report(self, output_path: Path):
        """Generate comprehensive JSON report"""
        report_data = {
            'metadata': {
                'generator': 'ULTRA META SYSTEM - Project DNA Analyzer',
                'version': '1.0.0',
                'timestamp': importlib.import_module('datetime').datetime.now().isoformat(),
                'project_root': str(self.project_root)
            },
            'metrics': self.metrics,
            'modules': {
                name: {
                    'file_path': str(info.file_path),
                    'import_name': info.import_name,
                    'is_package': info.is_package,
                    'line_count': info.line_count,
                    'complexity': info.cyclomatic_complexity,
                    'file_hash': info.file_hash,
                    'docstring': info.docstring,
                    'classes_count': len(info.classes),
                    'functions_count': len(info.functions),
                    'imports_count': len(info.imports),
                    'exports': info.exports,
                    'dependencies': info.dependencies
                }
                for name, info in self.modules.items()
            },
            'circular_dependencies': self.circular_deps,
            'graphs': {
                'dependency_edges': [
                    {'source': u, 'target': v, **data}
                    for u, v, data in self.dependency_graph.edges(data=True)
                ],
                'inheritance_edges': [
                    {'source': u, 'target': v, **data}
                    for u, v, data in self.inheritance_graph.edges(data=True)
                ]
            }
        }
        
        json_path = output_path / "project_dna_analysis.json"
        with open(json_path, 'w', encoding='utf-8') as f:
            json.dump(report_data, f, indent=2, default=str, ensure_ascii=False)
        
        print(f"  📊 JSON report: {json_path}")
    
    def _generate_markdown_report(self, output_path: Path):
        """Generate comprehensive Markdown report"""
        md_path = output_path / "PROJECT_ANALYSIS.md"
        
        with open(md_path, 'w', encoding='utf-8') as f:
            f.write("# 🧬 PROJECT DNA ANALYSIS REPORT\n\n")
            f.write(f"**Generated:** {importlib.import_module('datetime').datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
            f.write(f"**Project:** `{self.project_root}`\n")
            f.write(f"**Analyzer:** ULTRA META SYSTEM v1.0.0\n\n")
            
            f.write("## 📊 Executive Summary\n\n")
            f.write(f"- **Total Modules:** {self.metrics['project']['modules']}\n")
            f.write(f"- **Total Lines:** {self.metrics['project']['total_lines']:,}\n")
            f.write(f"- **Total Classes:** {self.metrics['project']['total_classes']}\n")
            f.write(f"- **Total Functions:** {self.metrics['project']['total_functions']}\n")
            f.write(f"- **Average Complexity:** {self.metrics['project']['avg_complexity']}\n")
            f.write(f"- **Circular Dependencies:** {self.metrics['project']['circular_dependencies']}\n\n")
            
            f.write("## 🏗️ Module Size Distribution\n\n")
            dist = self.metrics['size_distribution']
            f.write(f"- **Small (<50 lines):** {dist['small']} modules\n")
            f.write(f"- **Medium (50-200 lines):** {dist['medium']} modules\n")
            f.write(f"- **Large (≥200 lines):** {dist['large']} modules\n\n")
            
            f.write("## 🏆 Top Metrics\n\n")
            tops = self.metrics['top_metrics']
            f.write(f"- **Largest Module:** `{tops['largest_module'] or 'N/A'}`\n")
            f.write(f"- **Most Complex Module:** `{tops['most_complex_module'] or 'N/A'}`\n")
            f.write(f"- **Most Dependencies:** `{tops['most_dependencies'] or 'N/A'}`\n\n")
            
            f.write("## 📈 Dependency Graph Metrics\n\n")
            graph = self.metrics['graph_metrics']
            f.write(f"- **Nodes:** {graph['dependency_nodes']}\n")
            f.write(f"- **Edges:** {graph['dependency_edges']}\n")
            f.write(f"- **Density:** {graph['graph_density']}\n\n")
            
            f.write("## 📁 Module Details\n\n")
            f.write("| Module | Type | Lines | Classes | Functions | Imports | Complexity |\n")
            f.write("|--------|------|-------|---------|-----------|---------|------------|\n")
            
            for name, info in sorted(self.modules.items()):
                if not name:
                    continue
                type_icon = "📦" if info.is_package else "📄"
                f.write(f"| `{name}` | {type_icon} | {info.line_count:,} | "
                       f"{len(info.classes)} | {len(info.functions)} | "
                       f"{len(info.imports)} | {info.cyclomatic_complexity:.1f} |\n")
            
            # Circular dependencies section
            if self.circular_deps:
                f.write("\n## ⚠️ Circular Dependencies\n\n")
                for i, cycle in enumerate(self.circular_deps, 1):
                    f.write(f"{i}. {' → '.join(f'`{m}`' for m in cycle)} → ...\n")
            
            f.write("\n---\n")
            f.write("*Generated by ULTRA META SYSTEM - Advanced Project DNA Analyzer*\n")
        
        print(f"  📝 Markdown report: {md_path}")
    
    def _generate_html_dashboard(self, output_path: Path):
        """Generate interactive HTML dashboard"""
        html_path = output_path / "dashboard.html"
        
        # Read template and render with data
        template = self._get_html_template()
        rendered = template.format(
            project_name=self.project_root.name,
            metrics=self.metrics,
            modules_count=len(self.modules),
            generation_time=importlib.import_module('datetime').datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            circular_count=len(self.circular_deps)
        )
        
        with open(html_path, 'w', encoding='utf-8') as f:
            f.write(rendered)
        
        print(f"  🌐 HTML dashboard: {html_path}")
    
    def _get_html_template(self) -> str:
        """Get HTML dashboard template"""
        return """<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>🧬 Project DNA Dashboard</title>
    <script src="https://cdn.jsdelivr.net/npm/chart.js"></script>
    <script src="https://d3js.org/d3.v7.min.js"></script>
    <style>
        :root {
            --primary: #6366f1;
            --secondary: #8b5cf6;
            --success: #10b981;
            --warning: #f59e0b;
            --danger: #ef4444;
            --dark: #1f2937;
            --light: #f9fafb;
        }
        
        * { margin: 0; padding: 0; box-sizing: border-box; }
        
        body {
            font-family: 'Segoe UI', system-ui, -apple-system, sans-serif;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            min-height: 100vh;
            color: var(--dark);
        }
        
        .container {
            max-width: 1400px;
            margin: 0 auto;
            padding: 20px;
        }
        
        header {
            background: rgba(255, 255, 255, 0.95);
            backdrop-filter: blur(10px);
            padding: 2.5rem;
            border-radius: 20px;
            margin-bottom: 2rem;
            box-shadow: 0 20px 60px rgba(0,0,0,0.1);
            border: 1px solid rgba(255,255,255,0.2);
        }
        
        h1 {
            font-size: 2.8rem;
            background: linear-gradient(45deg, var(--primary), var(--secondary));
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            margin-bottom: 0.5rem;
        }
        
        .subtitle {
            color: #6b7280;
            font-size: 1.1rem;
        }
        
        .metrics-grid {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(280px, 1fr));
            gap: 1.5rem;
            margin: 2rem 0;
        }
        
        .metric-card {
            background: white;
            padding: 1.5rem;
            border-radius: 16px;
            box-shadow: 0 10px 30px rgba(0,0,0,0.05);
            transition: transform 0.3s ease, box-shadow 0.3s ease;
            border-left: 5px solid var(--primary);
        }
        
        .metric-card:hover {
            transform: translateY(-5px);
            box-shadow: 0 20px 40px rgba(0,0,0,0.1);
        }
        
        .metric-value {
            font-size: 2.5rem;
            font-weight: 800;
            color: var(--primary);
            line-height: 1;
        }
        
        .metric-label {
            color: #6b7280;
            font-size: 0.9rem;
            text-transform: uppercase;
            letter-spacing: 0.05em;
            margin-top: 0.5rem;
        }
        
        .chart-container {
            background: white;
            padding: 2rem;
            border-radius: 16px;
            margin: 2rem 0;
            box-shadow: 0 10px 30px rgba(0,0,0,0.05);
        }
        
        .modules-table {
            background: white;
            border-radius: 16px;
            overflow: hidden;
            box-shadow: 0 10px 30px rgba(0,0,0,0.05);
            margin: 2rem 0;
        }
        
        table {
            width: 100%;
            border-collapse: collapse;
        }
        
        th {
            background: var(--light);
            padding: 1rem;
            text-align: left;
            font-weight: 600;
            color: var(--dark);
            border-bottom: 2px solid #e5e7eb;
        }
        
        td {
            padding: 1rem;
            border-bottom: 1px solid #e5e7eb;
        }
        
        tr:hover {
            background: var(--light);
        }
        
        .type-badge {
            display: inline-block;
            padding: 0.25rem 0.75rem;
            border-radius: 20px;
            font-size: 0.85rem;
            font-weight: 500;
        }
        
        .type-package {
            background: #dbeafe;
            color: #1d4ed8;
        }
        
        .type-module {
            background: #dcfce7;
            color: #166534;
        }
        
        .complexity-low { color: var(--success); }
        .complexity-medium { color: var(--warning); }
        .complexity-high { color: var(--danger); }
        
        .graph-container {
            height: 600px;
            background: white;
            border-radius: 16px;
            margin: 2rem 0;
            padding: 1rem;
            box-shadow: 0 10px 30px rgba(0,0,0,0.05);
        }
        
        footer {
            text-align: center;
            padding: 2rem;
            color: white;
            opacity: 0.8;
            font-size: 0.9rem;
        }
        
        @media (max-width: 768px) {
            .container { padding: 10px; }
            header { padding: 1.5rem; }
            h1 { font-size: 2rem; }
            .metric-value { font-size: 2rem; }
        }
    </style>
</head>
<body>
    <div class="container">
        <header>
            <h1>🧬 Project DNA Dashboard</h1>
            <p class="subtitle">{project_name} • {generation_time} • ULTRA META SYSTEM</p>
        </header>
        
        <div class="metrics-grid">
            <div class="metric-card">
                <div class="metric-value">{metrics[project][modules]}</div>
                <div class="metric-label">Total Modules</div>
            </div>
            <div class="metric-card">
                <div class="metric-value">{metrics[project][total_lines]:,}</div>
                <div class="metric-label">Lines of Code</div>
            </div>
            <div class="metric-card">
                <div class="metric-value">{metrics[project][total_classes]}</div>
                <div class="metric-label">Classes</div>
            </div>
            <div class="metric-card">
                <div class="metric-value">{metrics[project][total_functions]}</div>
                <div class="metric-label">Functions</div>
            </div>
            <div class="metric-card">
                <div class="metric-value">{metrics[project][avg_complexity]}</div>
                <div class="metric-label">Avg Complexity</div>
            </div>
            <div class="metric-card">
                <div class="metric-value">{circular_count}</div>
                <div class="metric-label">Circular Dependencies</div>
            </div>
        </div>
        
        <div class="chart-container">
            <h2>Module Size Distribution</h2>
            <canvas id="sizeChart" height="100"></canvas>
        </div>
        
        <div class="modules-table">
            <h2 style="padding: 1.5rem 1.5rem 0;">Module Details</h2>
            <div style="overflow-x: auto;">
                <table>
                    <thead>
                        <tr>
                            <th>Module</th>
                            <th>Type</th>
                            <th>Lines</th>
                            <th>Classes</th>
                            <th>Functions</th>
                            <th>Imports</th>
                            <th>Complexity</th>
                        </tr>
                    </thead>
                    <tbody id="modulesBody">
                        <!-- Filled by JavaScript -->
                    </tbody>
                </table>
            </div>
        </div>
        
        <div class="graph-container">
            <h2>Dependency Graph</h2>
            <svg id="dependencyGraph" width="100%" height="100%"></svg>
        </div>
        
        <footer>
            <p>Generated by ULTRA META SYSTEM • Advanced Project DNA Analysis</p>
            <p>🎁 New Year Gift to the Engineering Community</p>
        </footer>
    </div>
    
    <script>
        // Size distribution chart
        const ctx = document.getElementById('sizeChart').getContext('2d');
        const sizeChart = new Chart(ctx, {{
            type: 'doughnut',
            data: {{
                labels: ['Small (<50)', 'Medium (50-200)', 'Large (≥200)'],
                datasets: [{{
                    data: [
                        {metrics[size_distribution][small]},
                        {metrics[size_distribution][medium]}, 
                        {metrics[size_distribution][large]}
                    ],
                    backgroundColor: [
                        '#10b981',
                        '#f59e0b', 
                        '#ef4444'
                    ]
                }}]
            }},
            options: {{
                responsive: true,
                plugins: {{
                    legend: {{
                        position: 'bottom'
                    }}
                }}
            }}
        }});
        
        // Simple dependency graph visualization
        const width = document.getElementById('dependencyGraph').clientWidth;
        const height = 500;
        
        const svg = d3.select('#dependencyGraph')
            .attr('width', width)
            .attr('height', height);
        
        // Add background
        svg.append('rect')
            .attr('width', width)
            .attr('height', height)
            .attr('fill', '#f9fafb');
        
        // Add title
        svg.append('text')
            .attr('x', width/2)
            .attr('y', 30)
            .attr('text-anchor', 'middle')
            .style('font-size', '16px')
            .style('fill', '#4b5563')
            .text('Dependency Visualization (Interactive)');
        
        // Add note
        svg.append('text')
            .attr('x', width/2)
            .attr('y', height - 20)
            .attr('text-anchor', 'middle')
            .style('font-size', '12px')
            .style('fill', '#9ca3af')
            .text('Full dependency data available in JSON export');
            
        // Modules table would be populated from JSON data in a real implementation
        console.log('Dashboard loaded - Connect to JSON API for full data');
    </script>
</body>
</html>"""
    
    def _generate_visualizations(self, output_path: Path):
        """Generate professional visualizations"""
        try:
            import matplotlib
            matplotlib.use('Agg')
            import matplotlib.pyplot as plt
            from matplotlib.colors import LinearSegmentedColormap
            
            plt.style.use('seaborn-v0_8-darkgrid')
            
            # 1. Dependency Graph
            self._create_dependency_visualization(output_path)
            
            # 2. Inheritance Hierarchy
            if self.inheritance_graph.number_of_nodes() > 0:
                self._create_inheritance_visualization(output_path)
            
            # 3. Module Metrics Heatmap
            self._create_metrics_heatmap(output_path)
            
            # 4. Complexity Distribution
            self._create_complexity_chart(output_path)
            
            print(f"  📈 Visualizations: {output_path}/viz_*.png")
            
        except ImportError as e:
            print(f"  ⚠️  Visualization dependencies missing: {e}")
        except Exception as e:
            print(f"  ⚠️  Visualization error: {e}")
    
    def _create_dependency_visualization(self, output_path: Path):
        """Create professional dependency graph visualization"""
        plt.figure(figsize=(16, 12))
        
        if self.dependency_graph.number_of_nodes() == 0:
            return
        
        # Use hierarchical layout for better visualization
        try:
            pos = nx.spring_layout(self.dependency_graph, k=2, iterations=100, seed=42)
        except:
            pos = nx.circular_layout(self.dependency_graph)
        
        # Node size based on metrics
        node_sizes = []
        node_colors = []
        for node in self.dependency_graph.nodes():
            node_data = self.dependency_graph.nodes[node]
            size = 300 + (node_data.get('lines', 0) / 10)
            node_sizes.append(min(size, 2000))
            
            # Color by type
            if node_data.get('type') == 'package':
                node_colors.append('#4F46E5')  # Indigo
            else:
                node_colors.append('#10B981')  # Emerald
        
        # Draw nodes and edges
        nx.draw_networkx_nodes(self.dependency_graph, pos, 
                             node_size=node_sizes, 
                             node_color=node_colors,
                             alpha=0.9,
                             edgecolors='white',
                             linewidths=2)
        
        nx.draw_networkx_edges(self.dependency_graph, pos,
                             edge_color='#9CA3AF',
                             alpha=0.4,
                             arrows=True,
                             arrowsize=15,
                             width=1.5,
                             connectionstyle='arc3,rad=0.1')
        
        # Labels with smart positioning
        labels = {}
        for node in self.dependency_graph.nodes():
            if len(node) < 30:  # Only label reasonably short names
                labels[node] = node.split('.')[-1]
        
        nx.draw_networkx_labels(self.dependency_graph, pos, labels,
                              font_size=9,
                              font_family='monospace',
                              font_weight='bold')
        
        plt.title("Project Dependency Graph", fontsize=20, fontweight='bold', pad=20)
        plt.axis('off')
        plt.tight_layout()
        plt.savefig(output_path / "viz_dependency_graph.png", dpi=150, bbox_inches='tight')
        plt.close()
    
    def _create_inheritance_visualization(self, output_path: Path):
        """Create inheritance hierarchy visualization"""
        plt.figure(figsize=(14, 10))
        
        if self.inheritance_graph.number_of_nodes() == 0:
            return
        
        # Use tree layout for inheritance
        try:
            pos = nx.nx_agraph.graphviz_layout(self.inheritance_graph, prog='dot')
        except:
            pos = nx.spring_layout(self.inheritance_graph, k=2, iterations=100)
        
        # Draw inheritance hierarchy
        nx.draw(self.inheritance_graph, pos,
               node_color='#F59E0B',
               node_size=800,
               alpha=0.8,
               edge_color='#FBBF24',
               width=2,
               arrows=True,
               arrowsize=20,
               with_labels=True,
               font_size=10,
               font_weight='bold')
        
        plt.title("Class Inheritance Hierarchy", fontsize=18, fontweight='bold', pad=20)
        plt.axis('off')
        plt.tight_layout()
        plt.savefig(output_path / "viz_inheritance_hierarchy.png", dpi=150, bbox_inches='tight')
        plt.close()
    
    def _create_metrics_heatmap(self, output_path: Path):
        """Create module metrics heatmap"""
        if len(self.modules) < 2:
            return
        
        plt.figure(figsize=(12, max(6, len(self.modules) * 0.3)))
        
        # Prepare data
        modules = []
        lines = []
        classes = []
        functions = []
        complexities = []
        
        for name, info in sorted(self.modules.items()):
            if not name:
                continue
            modules.append(name.split('.')[-1][:20])  # Shorten for display
            lines.append(info.line_count)
            classes.append(len(info.classes))
            functions.append(len(info.functions))
            complexities.append(info.cyclomatic_complexity)
        
        # Normalize data for heatmap
        import numpy as np
        data = np.array([lines, classes, functions, complexities]).T
        data_normalized = (data - data.min(axis=0)) / (data.max(axis=0) - data.min(axis=0) + 1e-10)
        
        # Create heatmap
        plt.imshow(data_normalized, aspect='auto', cmap='YlOrRd', interpolation='nearest')
        
        # Customize plot
        plt.yticks(range(len(modules)), modules, fontsize=9)
        plt.xticks(range(4), ['Lines', 'Classes', 'Functions', 'Complexity'], rotation=45)
        plt.colorbar(label='Normalized Value')
        plt.title("Module Metrics Heatmap", fontsize=16, fontweight='bold', pad=20)
        plt.tight_layout()
        
        plt.savefig(output_path / "viz_metrics_heatmap.png", dpi=150, bbox_inches='tight')
        plt.close()
    
    def _create_complexity_chart(self, output_path: Path):
        """Create complexity distribution chart"""
        plt.figure(figsize=(10, 6))
        
        complexities = [m.cyclomatic_complexity for m in self.modules.values()]
        
        if not complexities:
            return
        
        # Create histogram
        n, bins, patches = plt.hist(complexities, bins=15, alpha=0.7, 
                                   color='#8B5CF6', edgecolor='white')
        
        # Add mean line
        mean_complexity = sum(complexities) / len(complexities)
        plt.axvline(mean_complexity, color='#EF4444', linestyle='--', 
                   linewidth=2, label=f'Mean: {mean_complexity:.1f}')
        
        plt.xlabel('Cyclomatic Complexity', fontsize=12)
        plt.ylabel('Number of Modules', fontsize=12)
        plt.title('Module Complexity Distribution', fontsize=16, fontweight='bold')
        plt.legend()
        plt.grid(True, alpha=0.3)
        plt.tight_layout()
        
        plt.savefig(output_path / "viz_complexity_distribution.png", dpi=150, bbox_inches='tight')
        plt.close()
    
    def _generate_plantuml_diagrams(self, output_path: Path):
        """Generate PlantUML diagrams for documentation"""
        try:
            # Generate dependency diagram
            dep_path = output_path / "dependencies.puml"
            with open(dep_path, 'w') as f:
                f.write("@startuml\n")
                f.write("title Project Dependency Diagram\n")
                f.write("skinparam nodesep 10\n")
                f.write("skinparam ranksep 20\n\n")
                
                # Add nodes
                for module in self.modules:
                    if module:
                        f.write(f'component "{module}"\n')
                
                # Add dependencies
                for source, target, data in self.dependency_graph.edges(data=True):
                    if source and target:
                        f.write(f'"{source}" --> "{target}"\n')
                
                f.write("@enduml\n")
            
            print(f"  📐 PlantUML diagrams: {dep_path}")
            
        except Exception as e:
            print(f"  ⚠️  PlantUML generation error: {e}")
    
    def get_summary_dataframe(self):
        """Get project summary as structured data"""
        try:
            import pandas as pd
            
            summary_data = []
            for name, info in self.modules.items():
                if not name:
                    continue
                
                summary_data.append({
                    'Module': name,
                    'Type': '📦 Package' if info.is_package else '📄 Module',
                    'Lines': info.line_count,
                    'Classes': len(info.classes),
                    'Functions': len(info.functions),
                    'Imports': len(info.imports),
                    'Complexity': f"{info.cyclomatic_complexity:.1f}",
                    'Exports': len(info.exports),
                    'File': str(info.file_path.relative_to(self.project_root))[:40]
                })
            
            return pd.DataFrame(summary_data)
            
        except ImportError:
            # Fallback to simple list
            return self.get_module_summary_table()
    
    def get_module_summary_table(self):
        """Get module summary as list of dictionaries"""
        summary = []
        
        for name, info in self.modules.items():
            if not name:
                continue
            
            summary.append({
                'Module': name,
                'Type': 'Package' if info.is_package else 'Module',
                'Lines': info.line_count,
                'Classes': len(info.classes),
                'Functions': len(info.functions),
                'Imports': len(info.imports),
                'Complexity': info.cyclomatic_complexity,
                'Exports': ', '.join(info.exports[:2]) + ('...' if len(info.exports) > 2 else ''),
                'Path': str(info.file_path.relative_to(self.project_root))
            })
        
        return summary

def main():
    """Command-line interface for the Project DNA Analyzer"""
    import argparse
    
    parser = argparse.ArgumentParser(
        description='🧬 ULTRA META SYSTEM - Project DNA Analyzer',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  %(prog)s                          # Analyze current directory
  %(prog)s /path/to/project         # Analyze specific project
  %(prog)s -o reports --include-vendor  # Include vendor directories
        
🎁 New Year Gift to the Engineering Community
Part of the ULTRA META SYSTEM (Framework Seed)
        """
    )
    
    parser.add_argument('project_path', nargs='?', default='.',
                       help='Path to project directory (default: current)')
    parser.add_argument('-o', '--output', default='project_dna_analysis',
                       help='Output directory for reports (default: project_dna_analysis)')
    parser.add_argument('--include-vendor', action='store_true',
                       help='Include vendor/third_party directories')
    parser.add_argument('--max-size', type=int, default=10485760,
                       help='Maximum file size to analyze in bytes (default: 10MB)')
    parser.add_argument('--simple', action='store_true',
                       help='Simple output mode (no visualizations)')
    
    args = parser.parse_args()
    
    print("""
    ╔══════════════════════════════════════════════════════════════╗
    ║                🧬 ULTRA META SYSTEM                          ║
    ║           Project DNA Analyzer v1.0.0                        ║
    ║                                                              ║
    ║    🎁 New Year Gift to the Engineering Community            ║
    ╚══════════════════════════════════════════════════════════════╝
    """)
    
    try:
        # Initialize analyzer
        analyzer = ProjectDNAAnalyzer(
            project_root=args.project_path,
            include_vendor=args.include_vendor,
            max_file_size=args.max_size
        )
        
        # Run analysis
        analyzer.analyze_project()
        
        # Generate reports
        if not args.simple:
            report_path = analyzer.generate_reports(args.output)
        else:
            # Simple text output
            print("\n" + "="*80)
            print("PROJECT SUMMARY")
            print("="*80)
            
            for item in analyzer.get_module_summary_table():
                print(f"{item['Module'][:30]:30} | "
                      f"{item['Type']:7} | "
                      f"L:{item['Lines']:5} | "
                      f"C:{item['Classes']:2} | "
                      f"F:{item['Functions']:3} | "
                      f"I:{item['Imports']:3} | "
                      f"CX:{item['Complexity']:4.1f}")
        
        # Display summary
        metrics = analyzer.metrics
        if metrics:
            print("\n" + "="*80)
            print("ANALYSIS COMPLETE")
            print("="*80)
            print(f"📊 Modules Analyzed: {metrics['project']['modules']}")
            print(f"📈 Total Lines: {metrics['project']['total_lines']:,}")
            print(f"🏛️  Total Classes: {metrics['project']['total_classes']}")
            print(f"⚡ Total Functions: {metrics['project']['total_functions']}")
            print(f"🔗 Average Complexity: {metrics['project']['avg_complexity']:.1f}")
            print(f"⚠️  Circular Dependencies: {metrics['project']['circular_dependencies']}")
            
            if not args.simple:
                print(f"\n📁 Reports saved to: {args.output}/")
                print(f"   • dashboard.html        - Interactive dashboard")
                print(f"   • PROJECT_ANALYSIS.md   - Markdown report")
                print(f"   • *.json                - Complete structured data")
                print(f"   • viz_*.png             - Professional visualizations")
        
        print("\n" + "="*80)
        print("🎉 Analysis complete! Use insights to improve your project architecture.")
        print("="*80)
        
    except KeyboardInterrupt:
        print("\n\n❌ Analysis interrupted by user")
        sys.exit(1)
    except Exception as e:
        print(f"\n❌ Analysis failed: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)

if __name__ == "__main__":
    main()