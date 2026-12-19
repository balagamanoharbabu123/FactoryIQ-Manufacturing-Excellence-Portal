import React, { useState } from 'react';
import { ResponsiveContainer, BarChart, Bar, LineChart, Line, CartesianGrid, XAxis, YAxis, Tooltip, PieChart, Pie, Cell, Legend } from 'recharts';
import { group, period } from './metrics.js';
import { jsx as _jsx, jsxs as _jsxs } from "react/jsx-runtime";
const palette = ['#2464ec', '#13ac95', '#f2ab3b', '#ed6170', '#8564dc', '#3bbce0', '#517193', '#b76baf'];
function Plot({
  label,
  rows,
  type,
  wide,
  children
}) {
  const Chart = type === 'line' ? LineChart : BarChart;
  return _jsxs("section", {
    className: wide ? 'panel wide' : 'panel',
    children: [_jsxs("div", {
      className: "between",
      children: [_jsx("h3", {
        children: label
      }), children]
    }), !rows.length ? _jsx("p", {
      children: "No matching records"
    }) : _jsx(ResponsiveContainer, {
      width: "100%",
      height: 225,
      children: type === 'pie' ? _jsxs(PieChart, {
        children: [_jsx(Pie, {
          data: rows,
          dataKey: "value",
          nameKey: "name",
          innerRadius: 55,
          outerRadius: 78,
          paddingAngle: 3,
          children: rows.map((r, i) => _jsx(Cell, {
            fill: palette[i % 8]
          }, i))
        }), _jsx(Tooltip, {}), _jsx(Legend, {
          iconType: "circle",
          iconSize: 8
        })]
      }) : _jsxs(Chart, {
        data: rows,
        margin: {
          right: 15,
          top: 12,
          left: 0
        },
        children: [_jsx(CartesianGrid, {
          vertical: false,
          stroke: "#e9edf5"
        }), _jsx(XAxis, {
          dataKey: "name",
          tickLine: false,
          axisLine: false,
          minTickGap: 20
        }), _jsx(YAxis, {
          axisLine: false,
          tickLine: false,
          width: 54
        }), _jsx(Tooltip, {}), type === 'line' ? _jsx(Line, {
          type: "monotone",
          strokeWidth: 3,
          stroke: palette[0],
          dataKey: "value",
          dot: rows.length < 15
        }) : _jsx(Bar, {
          dataKey: "value",
          fill: palette[0],
          radius: [5, 5, 0, 0],
          maxBarSize: 50
        })]
      })
    })]
  });
}
export default function Charts({
  db,
  all,
  section,
  raw
}) {
  const [by, set] = useState('Week');
  const a = db.production_records || [];
  const key = x => by === 'Shift' ? x.shift : by === 'Line' ? 'Line ' + x.line : by === 'Site' ? 'Site ' + raw.projects.find(p => p.id === x.project)?.facility : period(x.date, by);
  const overview = !section || all;
  return _jsxs("div", {
    className: "plots",
    children: [(overview || section === 'Production') && _jsx(Plot, {
      wide: true,
      label: "Production output",
      type: "line",
      rows: group(a, key, 'actual'),
      children: _jsx("select", {
        value: by,
        onChange: e => set(e.target.value),
        children: ['Day', 'Week', 'Month', 'Shift', 'Line', 'Site'].map(v => _jsx("option", {
          children: v
        }, v))
      })
    }), (overview || section === 'Projects') && _jsx(Plot, {
      label: "Project health",
      type: "pie",
      rows: group(db.projects, x => x.status)
    }), (all || section === 'Projects') && _jsx(Plot, {
      label: "Project progress (%)",
      rows: group(db.projects, x => '#' + x.id, 'progress')
    }), (all || section === 'Production') && _jsx(Plot, {
      label: "Monthly output",
      rows: group(a, x => x.date.slice(0, 7), 'actual')
    }), (all || section === 'Quality') && db.defects && _jsx(Plot, {
      label: "Defects by category",
      rows: group(db.defects, x => x.category).sort((a, b) => b.value - a.value)
    }), (all || section === 'Inventory') && db.inventory_items && _jsx(Plot, {
      label: "Stock by warehouse",
      type: "pie",
      rows: group(db.inventory_items, x => x.location, 'stock')
    }), (all || section === 'Logistics') && _jsx(Plot, {
      label: "Shipment status",
      type: "pie",
      rows: group(db.shipments, x => x.status)
    }), (all || section === 'Supply chain') && db.suppliers && _jsx(Plot, {
      label: "Supplier performance (%)",
      rows: group(db.suppliers, x => x.name, 'performance')
    }), (all || section === 'After-sales') && _jsx(Plot, {
      label: "Monthly returns",
      type: "line",
      rows: group(db.rma_requests, x => x.created_at.slice(0, 7))
    })]
  });
}
