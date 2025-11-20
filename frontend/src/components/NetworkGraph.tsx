import React, { useEffect, useRef } from 'react';
import * as d3 from 'd3';
import { geoMercator, geoPath } from 'd3-geo';

interface Node {
  id: string;
  type: 'guard' | 'middle' | 'exit' | 'client';
  ip?: string;
  country?: string;
}

interface Link {
  source: string;
  target: string;
  confidence: number;
}

interface NetworkGraphProps {
  nodes: Node[];
  links: Link[];
}

// Country coordinates (longitude, latitude)
const countryCoordinates: { [key: string]: [number, number] } = {
  'US': [-95.7129, 37.0902],
  'IN': [78.9629, 20.5937],
  'DE': [10.4515, 51.1657],
  'NL': [5.2913, 52.1326],
  'GB': [-3.4360, 55.3781],
  'FR': [2.2137, 46.2276],
  'JP': [138.2529, 36.2048],
  'CN': [104.1954, 35.8617],
  'RU': [105.3188, 61.5240],
  'BR': [-51.9253, -14.2350],
  'AU': [133.7751, -25.2744],
  'CA': [-106.3468, 56.1304],
  'SE': [18.6435, 60.1282],
  'CH': [8.2275, 46.8182],
  'SG': [103.8198, 1.3521],
  'LOCAL': [78.9629, 20.5937], // Default to India for local IPs
};

const NetworkGraph: React.FC<NetworkGraphProps> = ({ nodes, links }) => {
  const svgRef = useRef<SVGSVGElement>(null);

  useEffect(() => {
    if (!svgRef.current || nodes.length === 0) return;

    const svg = d3.select(svgRef.current);
    svg.selectAll('*').remove();

    const width = 1200;
    const height = 600;

    svg.attr('width', width).attr('height', height);

    const g = svg.append('g');

    // Create map projection
    const projection = geoMercator()
      .scale(190)
      .center([0, 20])
      .translate([width / 2, height / 2]);

    const path = geoPath().projection(projection);

    // Draw ocean background
    g.append('rect')
      .attr('width', width)
      .attr('height', height)
      .attr('fill', '#d4e7f5');

    // Detailed world map with accurate continent shapes
    const worldData = {
      "type": "FeatureCollection",
      "features": [
        {
          "type": "Feature",
          "properties": { "name": "North America" },
          "geometry": {
            "type": "Polygon",
            "coordinates": [[
              [-168, 65], [-168, 54], [-164, 54], [-130, 54], [-130, 48], [-125, 48], 
              [-123, 49], [-123, 48], [-110, 49], [-110, 45], [-93, 49], [-89, 48],
              [-82, 45], [-82, 42], [-82, 28], [-80, 25], [-81, 20], [-88, 18], [-92, 18],
              [-97, 26], [-100, 29], [-106, 32], [-109, 32], [-111, 31], [-114, 32],
              [-117, 32], [-117, 49], [-130, 54], [-140, 60], [-168, 65]
            ]]
          }
        },
        {
          "type": "Feature",
          "properties": { "name": "South America" },
          "geometry": {
            "type": "Polygon",
            "coordinates": [[
              [-81, 9], [-78, 1], [-78, -3], [-76, -7], [-73, -18], [-70, -18],
              [-70, -30], [-71, -40], [-73, -50], [-68, -55], [-63, -55],
              [-58, -51], [-58, -35], [-57, -30], [-53, -25], [-50, -15],
              [-50, -8], [-49, -2], [-50, 2], [-55, 2], [-60, 5], [-65, 10],
              [-72, 12], [-78, 9], [-81, 9]
            ]]
          }
        },
        {
          "type": "Feature",
          "properties": { "name": "Europe" },
          "geometry": {
            "type": "Polygon",
            "coordinates": [[
              [-10, 36], [-8, 42], [-2, 43], [3, 43], [7, 45], [10, 47],
              [13, 47], [16, 48], [22, 49], [26, 54], [30, 60], [28, 70],
              [20, 70], [15, 68], [10, 62], [5, 60], [0, 60], [-5, 58],
              [-8, 55], [-10, 50], [-10, 36]
            ]]
          }
        },
        {
          "type": "Feature",
          "properties": { "name": "Africa" },
          "geometry": {
            "type": "Polygon",
            "coordinates": [[
              [-17, 28], [-12, 28], [-5, 36], [10, 37], [18, 33], [25, 32],
              [35, 32], [40, 28], [43, 16], [43, 12], [50, -1], [42, -7],
              [38, -18], [33, -29], [30, -30], [28, -33], [18, -35],
              [12, -33], [10, -15], [15, -4], [18, 8], [15, 15], [10, 20],
              [5, 25], [-5, 28], [-17, 28]
            ]]
          }
        },
        {
          "type": "Feature",
          "properties": { "name": "Asia" },
          "geometry": {
            "type": "Polygon",
            "coordinates": [[
              [30, 70], [40, 72], [60, 72], [80, 70], [100, 65], [120, 55],
              [130, 50], [135, 45], [140, 35], [142, 25], [138, 20], [135, 10],
              [130, 5], [125, 1], [118, -5], [110, -8], [103, -8], [95, -2],
              [90, 5], [85, 8], [77, 10], [70, 15], [68, 25], [65, 30],
              [60, 35], [55, 40], [50, 45], [45, 50], [40, 55], [35, 60],
              [30, 65], [30, 70]
            ]]
          }
        },
        {
          "type": "Feature",
          "properties": { "name": "Australia" },
          "geometry": {
            "type": "Polygon",
            "coordinates": [[
              [113, -10], [118, -12], [123, -14], [130, -15], [135, -18],
              [140, -22], [145, -28], [148, -35], [150, -39], [153, -43],
              [150, -43], [145, -42], [140, -38], [135, -35], [130, -32],
              [125, -30], [120, -28], [115, -25], [113, -22], [113, -10]
            ]]
          }
        },
        {
          "type": "Feature",
          "properties": { "name": "Antarctica" },
          "geometry": {
            "type": "Polygon",
            "coordinates": [[
              [-180, -60], [180, -60], [180, -90], [-180, -90], [-180, -60]
            ]]
          }
        }
      ]
    };

    // Draw continents
    g.selectAll('.country')
      .data(worldData.features)
      .enter()
      .append('path')
      .attr('class', 'country')
      .attr('d', path as any)
      .attr('fill', '#ffffff')
      .attr('stroke', '#cccccc')
      .attr('stroke-width', 1);

    // Color scale for node types
    const colorScale = d3.scaleOrdinal<string>()
      .domain(['guard', 'middle', 'exit', 'client'])
      .range(['#3b82f6', '#fbbf24', '#ef4444', '#a855f7']);

    // Position nodes based on country coordinates
    const positionedNodes = nodes.map(node => {
      const country = node.country || 'US';
      const coords = countryCoordinates[country] || countryCoordinates['US'];
      const projected = projection(coords) || [width / 2, height / 2];
      
      return {
        ...node,
        x: projected[0] + (Math.random() - 0.5) * 15,
        y: projected[1] + (Math.random() - 0.5) * 15
      };
    });

    // Draw connection lines with curves
    const linkGroup = g.append('g').attr('class', 'links');
    
    links.forEach((link, idx) => {
      const sourceNode = positionedNodes.find(n => n.id === link.source);
      const targetNode = positionedNodes.find(n => n.id === link.target);
      
      if (sourceNode && sourceNode.x && sourceNode.y && targetNode && targetNode.x && targetNode.y) {
        const sx = sourceNode.x;
        const sy = sourceNode.y;
        const tx = targetNode.x;
        const ty = targetNode.y;
        
        // Calculate great circle arc for realistic routing
        const dx = tx - sx;
        const dy = ty - sy;
        const dist = Math.sqrt(dx * dx + dy * dy);
        const curvature = 0.3;
        const midX = (sx + tx) / 2;
        const midY = (sy + ty) / 2 - dist * curvature;
        
        linkGroup.append('path')
          .attr('d', `M ${sx},${sy} Q ${midX},${midY} ${tx},${ty}`)
          .attr('stroke', '#2563eb')
          .attr('stroke-width', link.confidence * 3 + 1)
          .attr('stroke-opacity', 0.7)
          .attr('fill', 'none')
          .attr('stroke-dasharray', '10,5')
          .style('filter', 'drop-shadow(0 0 6px rgba(37, 99, 235, 0.8))')
          .append('title')
          .text(`${link.source} → ${link.target}\nConfidence: ${(link.confidence * 100).toFixed(0)}%`);
        
        // Animated marker
        const marker = linkGroup.append('circle')
          .attr('r', 5)
          .attr('fill', '#3b82f6')
          .attr('cx', sx)
          .attr('cy', sy)
          .style('filter', 'drop-shadow(0 0 4px rgba(59, 130, 246, 1))');
        
        const animateMarkerFunc = () => {
          marker
            .attr('cx', sx)
            .attr('cy', sy)
            .attr('opacity', 1)
            .transition()
            .duration(2500)
            .ease(d3.easeLinear)
            .attr('cx', tx)
            .attr('cy', ty)
            .transition()
            .duration(200)
            .attr('opacity', 0)
            .on('end', () => {
              setTimeout(animateMarkerFunc, 300);
            });
        };
        
        animateMarkerFunc();
      }
    });

    // Draw nodes
    const nodeGroup = g.append('g').attr('class', 'nodes');
    
    positionedNodes.forEach(node => {
      if (!node.x || !node.y) return;
      
      const nodeG = nodeGroup.append('g')
        .attr('transform', `translate(${node.x},${node.y})`)
        .style('cursor', 'pointer');
      
      // Outer glow ring (animated)
      const glowRing = nodeG.append('circle')
        .attr('r', 20)
        .attr('fill', 'none')
        .attr('stroke', colorScale(node.type))
        .attr('stroke-width', 2.5)
        .attr('opacity', 0.5);
      
      const animatePulse = () => {
        glowRing
          .transition()
          .duration(1200)
          .attr('r', 28)
          .attr('opacity', 0)
          .transition()
          .duration(0)
          .attr('r', 20)
          .attr('opacity', 0.5)
          .on('end', animatePulse);
      };
      animatePulse();
      
      // Main node circle
      nodeG.append('circle')
        .attr('r', 16)
        .attr('fill', colorScale(node.type))
        .attr('stroke', '#ffffff')
        .attr('stroke-width', 3)
        .style('filter', `drop-shadow(0 0 10px ${colorScale(node.type)})`)
        .on('mouseover', function() {
          d3.select(this)
            .transition()
            .duration(200)
            .attr('r', 20);
        })
        .on('mouseout', function() {
          d3.select(this)
            .transition()
            .duration(200)
            .attr('r', 16);
        })
        .append('title')
        .text(`${node.id}\nType: ${node.type.toUpperCase()}\nIP: ${node.ip || 'N/A'}\nCountry: ${node.country || 'Unknown'}`);
      
      // Country code label (above node)
      nodeG.append('text')
        .attr('dy', -28)
        .attr('text-anchor', 'middle')
        .attr('font-size', 12)
        .attr('fill', '#1e293b')
        .attr('font-weight', 'bold')
        .style('text-shadow', '1px 1px 2px #fff, -1px -1px 2px #fff, 1px -1px 2px #fff, -1px 1px 2px #fff')
        .text(node.country || '??');
      
      // Node type label (below node)
      nodeG.append('text')
        .attr('dy', 38)
        .attr('text-anchor', 'middle')
        .attr('font-size', 11)
        .attr('fill', '#475569')
        .attr('font-weight', '600')
        .style('text-shadow', '1px 1px 1px #fff, -1px -1px 1px #fff')
        .text(node.type.toUpperCase());
    });

    // Zoom behavior
    const zoom = d3.zoom()
      .scaleExtent([0.8, 5])
      .on('zoom', (event) => {
        g.attr('transform', event.transform);
      });

    svg.call(zoom as any);

  }, [nodes, links]);

  return (
    <div className="bg-slate-800 rounded-lg p-4">
      <h3 className="text-lg font-semibold mb-4">Network Topology</h3>
      <svg ref={svgRef} className="w-full border border-slate-700 rounded"></svg>
      <div className="flex gap-4 mt-4 text-sm">
        <div className="flex items-center gap-2">
          <div className="w-3 h-3 rounded-full bg-blue-500"></div>
          <span>Guard</span>
        </div>
        <div className="flex items-center gap-2">
          <div className="w-3 h-3 rounded-full bg-yellow-500"></div>
          <span>Middle</span>
        </div>
        <div className="flex items-center gap-2">
          <div className="w-3 h-3 rounded-full bg-red-500"></div>
          <span>Exit</span>
        </div>
        <div className="flex items-center gap-2">
          <div className="w-3 h-3 rounded-full bg-purple-500"></div>
          <span>Client</span>
        </div>
      </div>
    </div>
  );
};

export default NetworkGraph;
