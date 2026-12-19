import React, { useState, useEffect } from 'react';
import { createRoot } from 'react-dom/client';
import { HashRouter, Routes, Route, useNavigate, useParams, Navigate } from 'react-router-dom';
import { Factory, LayoutDashboard, FolderKanban, ShieldCheck, Boxes, Truck, Wrench, Files, ChartNoAxesCombined, Bell, Settings, Users, Search, Menu, LogOut, Package, SlidersHorizontal, Printer, ArrowRight, RefreshCw } from 'lucide-react';
import { api, message } from './api.js';
import { enrich, metrics, title } from './metrics.js';
import { Table, Editor, label, Badge } from './Records.js';
import Charts from './Charts.js';
import { jsx as _jsx, jsxs as _jsxs, Fragment as _Fragment } from "react/jsx-runtime";
const icons = {
  Dashboard: LayoutDashboard,
  Projects: FolderKanban,
  Production: Factory,
  Quality: ShieldCheck,
  'Supply chain': Package,
  Inventory: Boxes,
  Logistics: Truck,
  'After-sales': Wrench,
  Documents: Files,
  Analytics: ChartNoAxesCombined,
  Notifications: Bell,
  Administration: Users,
  Settings
};
const home = {
  Projects: 'projects',
  Production: 'production_records',
  Quality: 'inspections',
  'Supply chain': 'suppliers',
  Inventory: 'inventory_items',
  Logistics: 'shipments',
  'After-sales': 'rma_requests',
  Documents: 'documents',
  Administration: 'users',
  Notifications: 'notifications'
};
const base = {
  project: '',
  customer: '',
  facility: '',
  status: '',
  from: '',
  to: ''
};
function Brand() {
  return _jsxs("div", {
    className: "brand",
    children: [_jsx(Factory, {}), "Factory", _jsx("span", {
      children: "IQ"
    })]
  });
}
function Login({
  start,
  run
}) {
  const [email, set] = useState('admin@factoryiq.test'),
    [password, pass] = useState(''),
    [busy, wait] = useState(false);
  return _jsxs("div", {
    className: "login",
    children: [_jsxs("section", {
      children: [_jsx(Brand, {}), _jsxs("div", {
        children: [_jsx("small", {
          children: "NEXGILE   /   MANUFACTURING"
        }), _jsxs("h1", {
          children: ["From first build", _jsx("br", {}), "to final delivery."]
        }), _jsx("p", {
          children: "Projects, production and quality in one workspace."
        })]
      }), _jsx("span", {
        children: "Manufacturing Excellence Portal"
      })]
    }), _jsxs("form", {
      onSubmit: e => {
        e.preventDefault();
        wait(true);
        run(async () => {
          sessionStorage.token = (await api.post('/auth/login', {
            email,
            password
          })).data.token;
          await start();
        }).finally(() => wait(false));
      },
      children: [_jsx("h1", {
        children: "Sign in"
      }), _jsx("p", {
        children: "Enter your FactoryIQ credentials."
      }), _jsxs("label", {
        children: ["Email", _jsx("input", {
          type: "email",
          required: true,
          value: email,
          onChange: e => set(e.target.value)
        })]
      }), _jsxs("label", {
        children: ["Password", _jsx("input", {
          type: "password",
          required: true,
          value: password,
          onChange: e => pass(e.target.value)
        })]
      }), _jsxs("button", {
        disabled: busy,
        className: "primary",
        children: [busy ? 'Connecting…' : 'Sign in', _jsx(ArrowRight, {})]
      }), _jsx("p", {
        children: "Local demo password \xB7 FactoryIQ!2026"
      })]
    })]
  });
}
function Cards({
  data
}) {
  return _jsx("div", {
    className: "cards",
    children: Object.entries(data).map(([key, v]) => _jsxs("section", {
      children: [_jsx("span", {
        children: key
      }), _jsx("strong", {
        children: v.toLocaleString('en-IN')
      })]
    }, key))
  });
}
function SettingsForm({
  profile,
  run,
  exit
}) {
  return _jsxs("form", {
    className: "panel settings",
    onSubmit: e => {
      e.preventDefault();
      const data = Object.fromEntries(new FormData(e.target));
      run(async () => {
        await api.put('/auth/password', data);
        exit();
      });
    },
    children: [_jsxs("h3", {
      children: [profile.user.name, " \xB7 ", profile.role]
    }), _jsx("p", {
      children: profile.user.email
    }), _jsxs("label", {
      children: ["Current password", _jsx("input", {
        name: "current",
        type: "password",
        required: true
      })]
    }), _jsxs("label", {
      children: ["New password", _jsx("input", {
        name: "new",
        type: "password",
        minLength: 10,
        required: true
      })]
    }), _jsx("button", {
      className: "primary",
      children: "Change password and sign out"
    })]
  });
}
function Portal({
  profile,
  raw,
  reload,
  run
}) {
  const nav = useNavigate(),
    {
      page = 'dashboard'
    } = useParams();
  const {
    catalog,
    user,
    role
  } = profile;
  const admin = user.role === 1;
  const [menu, toggle] = useState(false),
    [drawer, show] = useState(null),
    [q, search] = useState(''),
    [f, filter] = useState(base),
    [custom, configure] = useState(false);
  const key = 'views-' + user.id;
  const [widgets, choose] = useState(() => JSON.parse(localStorage.getItem('widgets' + key) || '[]'));
  const [saved, save] = useState(() => JSON.parse(localStorage.getItem(key) || '{}'));
  const kind = raw[page] && catalog[page] ? page : null;
  const section = kind === 'notifications' ? 'Notifications' : kind ? catalog[kind].section : {
    dashboard: 'Dashboard',
    analytics: 'Analytics',
    settings: 'Settings'
  }[page];
  const db = Object.fromEntries(Object.entries(raw).map(([k, a]) => [k, a.map(x => enrich(k, x, raw))]));
  const categories = Object.keys(icons).filter(s => !home[s] || db[home[s]] && (s !== 'Administration' || admin));
  const tabs = Object.keys(db).filter(k => catalog[k].section === section && k !== 'notifications');
  const go = k => {
    toggle(false);
    search('');
    show(null);
    filter(base);
    nav('/' + k);
  };
  const open = (kind, record) => {
    search('');
    show({
      kind,
      record
    });
  };
  const exit = () => {
    sessionStorage.removeItem('token');
    location.hash = '/dashboard';
    location.reload();
  };
  if (!section || !categories.includes(section)) return _jsx(Navigate, {
    replace: true,
    to: "/dashboard"
  });
  const match = (o, k) => {
    const p = k === 'projects' ? o : db.projects.find(x => x.id === o.project);
    const date = (o.date || o.dispatch || (typeof o.planned === 'string' ? o.planned : null) || o.start || o.created_at).slice(0, 10);
    return (!f.project || p?.id == f.project) && (!f.customer || p?.customer == f.customer) && (!f.facility || (p?.facility || o.facility) == f.facility) && (!f.status || o.status === f.status) && (!f.from || date >= f.from) && (!f.to || date <= f.to);
  };
  const view = Object.fromEntries(Object.entries(db).map(([k, a]) => [k, a.filter(o => match(o, k))]));
  const stats = metrics(view),
    overview = section === 'Dashboard' || section === 'Analytics';
  const totals = Object.assign({}, ...Object.entries(stats).filter(([s]) => categories.includes(s)).map(([s, data]) => Object.fromEntries(Object.entries(data).map(([k, v]) => [s + ' · ' + k, v]))));
  const defaults = ['Projects · Projects', 'Production · Output', 'Production · Yield', 'Logistics · On time', 'Projects · Delayed', 'Production · Defects', 'Inventory · Available', 'After-sales · Open returns'];
  const selected = widgets.length ? widgets : defaults;
  const result = q.trim() ? Object.entries(db).filter(([k]) => k !== 'users' || admin).flatMap(([k, a]) => a.filter(o => Object.values(o).join(' ').toLowerCase().includes(q.trim().toLowerCase())).map(o => [k, o])).slice(0, 30) : [];
  const unread = db.notifications.filter(n => n.status === 'Unread').length;
  const statuses = [...new Set((kind ? db[kind] : Object.values(db).flat()).map(x => x.status).filter(Boolean))];
  const apply = (k, v) => filter({
    ...f,
    [k]: v
  });
  return _jsxs("div", {
    className: "app",
    children: [_jsxs("aside", {
      className: menu ? 'active' : '',
      children: [_jsx(Brand, {}), _jsx("small", {
        children: "WORKSPACE"
      }), categories.map(s => {
        const Icon = icons[s];
        return _jsxs("button", {
          className: section === s ? 'selected' : '',
          onClick: () => go(home[s] || s.toLowerCase()),
          children: [_jsx(Icon, {}), s, s === 'Notifications' && unread > 0 && _jsx("b", {
            children: unread
          })]
        }, s);
      }), _jsxs("button", {
        className: "logout",
        onClick: () => run(async () => {
          try {
            await api.post('/auth/logout');
          } finally {
            exit();
          }
        }),
        children: [_jsx(LogOut, {}), "Sign out"]
      })]
    }), _jsxs("main", {
      children: [_jsxs("header", {
        children: [_jsx("button", {
          className: "hamb",
          onClick: () => toggle(!menu),
          children: _jsx(Menu, {})
        }), _jsxs("div", {
          className: "search",
          children: [_jsx(Search, {}), _jsx("input", {
            type: "search",
            placeholder: "Search all records\u2026",
            value: q,
            onChange: e => search(e.target.value),
            onKeyDown: e => {
              if (e.key === 'Escape') search('');
            }
          }), q && _jsx("div", {
            className: "results",
            children: result.length ? result.map(([k, o]) => _jsxs("button", {
              onClick: () => open(k, o),
              children: [title(k), " / ", label(o)]
            }, k + o.id)) : _jsx("p", {
              children: "No results"
            })
          })]
        }), _jsx("button", {
          title: "Refresh",
          onClick: () => run(reload),
          children: _jsx(RefreshCw, {})
        }), _jsxs("button", {
          onClick: () => go('notifications'),
          children: [_jsx(Bell, {}), unread || '']
        }), _jsxs("button", {
          onClick: () => go('settings'),
          children: [_jsx("b", {
            children: user.name[0]
          }), _jsxs("span", {
            children: [user.name, _jsx("small", {
              children: role
            })]
          })]
        })]
      }), _jsxs("article", {
        children: [_jsxs("div", {
          className: "between",
          children: [_jsxs("div", {
            children: [_jsxs("small", {
              children: ["Nexgile / FactoryIQ / ", section]
            }), _jsx("h1", {
              children: section === 'Dashboard' ? 'Operations overview' : section
            })]
          }), _jsxs("div", {
            className: "actions",
            children: [section === 'Dashboard' && _jsxs("button", {
              onClick: () => configure(!custom),
              children: [_jsx(SlidersHorizontal, {}), "Widgets"]
            }), _jsxs("button", {
              onClick: () => window.print(),
              children: [_jsx(Printer, {}), "Print / PDF"]
            })]
          })]
        }), custom && section === 'Dashboard' && _jsx("section", {
          className: "panel options",
          children: Object.keys(totals).map(k => _jsxs("label", {
            children: [_jsx("input", {
              type: "checkbox",
              checked: selected.includes(k),
              onChange: () => {
                const a = selected.includes(k) ? selected.filter(x => x !== k) : selected.concat(k);
                choose(a);
                localStorage.setItem('widgets' + key, JSON.stringify(a));
              }
            }), k]
          }, k))
        }), tabs.length > 1 && _jsx("div", {
          className: "tabs",
          children: tabs.map(k => _jsx("button", {
            className: k === kind ? 'chosen' : '',
            onClick: () => go(k),
            children: title(k)
          }, k))
        }), !['Settings', 'Administration', 'Notifications'].includes(section) && _jsxs("div", {
          className: "filters",
          children: [['project', 'facility', 'customer'].map(k => db[k === 'facility' ? 'facilities' : k + 's'] && _jsxs("select", {
            "aria-label": k,
            value: f[k],
            onChange: e => apply(k, e.target.value),
            children: [_jsxs("option", {
              value: "",
              children: ["All ", k === 'facility' ? 'sites' : k + 's']
            }), db[k === 'facility' ? 'facilities' : k + 's'].map(x => _jsx("option", {
              value: x.id,
              children: x.name
            }, x.id))]
          }, k)), _jsxs("select", {
            "aria-label": "Status",
            value: f.status,
            onChange: e => apply('status', e.target.value),
            children: [_jsx("option", {
              value: "",
              children: "All statuses"
            }), statuses.map(s => _jsx("option", {
              children: s
            }, s))]
          }), ['from', 'to'].map(k => _jsxs("label", {
            children: [title(k), " ", _jsx("input", {
              type: "date",
              value: f[k],
              onChange: e => apply(k, e.target.value)
            })]
          }, k)), _jsx("button", {
            onClick: () => filter(base),
            children: "Clear"
          }), _jsx("button", {
            onClick: () => {
              const name = prompt('View name');
              if (name) {
                const views = {
                  ...saved,
                  [name]: f
                };
                save(views);
                localStorage.setItem(key, JSON.stringify(views));
              }
            },
            children: "Save view"
          }), Object.keys(saved).length > 0 && _jsxs("select", {
            value: "",
            onChange: e => {
              if (e.target.value) filter(saved[e.target.value]);
            },
            children: [_jsx("option", {
              value: "",
              children: "Saved views"
            }), Object.keys(saved).map(x => _jsx("option", {
              children: x
            }, x))]
          })]
        }), overview && _jsx(Cards, {
          data: section === 'Analytics' ? totals : Object.fromEntries(selected.filter(k => k in totals).map(k => [k, totals[k]]))
        }), stats[section] && _jsx(Cards, {
          data: stats[section]
        }), (overview || stats[section]) && _jsx(Charts, {
          raw: raw,
          db: view,
          section: overview ? null : section,
          all: section === 'Analytics'
        }), section === 'Dashboard' && _jsxs(_Fragment, {
          children: [_jsx(Table, {
            compact: true,
            kind: "projects",
            cat: catalog.projects,
            rows: view.projects,
            db: db,
            open: open
          }), _jsxs("section", {
            className: "panel",
            children: [_jsx("h3", {
              children: "Milestone watch"
            }), view.milestones.filter(x => x.status !== 'Completed').sort((x, y) => x.planned.localeCompare(y.planned)).slice(0, 6).map(x => _jsxs("button", {
              className: "watch",
              onClick: () => open('milestones', x),
              children: [label(db.projects.find(p => p.id === x.project)), " \xB7 ", x.name, " \xB7 ", x.planned, _jsx(Badge, {
                value: x.schedule === 'Overdue' ? 'Overdue' : x.status
              })]
            }, x.id))]
          })]
        }), kind && _jsx(Table, {
          kind: kind,
          cat: catalog[kind],
          rows: view[kind],
          db: db,
          open: open,
          add: file => file ? run(async () => {
            const body = new FormData();
            body.append('file', file);
            await api.post('/import/forecasts', body);
            await reload();
          }) : open(kind, null)
        }, kind), section === 'Settings' && _jsx(SettingsForm, {
          profile,
          run,
          exit
        })]
      })]
    }), drawer && _jsx(Editor, {
      ...drawer,
      profile,
      db,
      run,
      reload,
      open,
      close: () => show(null),
      project: f.project
    }, drawer.kind + drawer.record?.id)]
  });
}
function App() {
  const [profile, set] = useState(),
    [raw, update] = useState(),
    [err, error] = useState(''),
    [loading, wait] = useState(!!sessionStorage.token);
  async function run(fn) {
    error('');
    try {
      await fn();
    } catch (e) {
      error(message(e));
    } finally {
      wait(false);
    }
  }
  async function reload() {
    update((await api.get('/analytics/executive')).data);
  }
  async function start() {
    const me = (await api.get('/auth/me')).data;
    await reload();
    set(me);
  }
  useEffect(() => {
    if (sessionStorage.token) run(start);
  }, []);
  useEffect(() => {
    if (profile) {
      const timer = setInterval(() => {
        if (!document.hidden) reload().catch(e => error(message(e)));
      }, 60000);
      return () => clearInterval(timer);
    }
  }, [profile]);
  return _jsxs(_Fragment, {
    children: [err && _jsxs("button", {
      className: "error",
      onClick: () => error(''),
      children: [err, " \xD7"]
    }), loading ? _jsx("p", {
      children: "Loading FactoryIQ\u2026"
    }) : profile ? _jsxs(Routes, {
      children: [_jsx(Route, {
        path: "/:page?",
        element: _jsx(Portal, {
          profile,
          raw,
          reload,
          run
        })
      }), _jsx(Route, {
        path: "*",
        element: _jsx(Navigate, {
          to: "/dashboard"
        })
      })]
    }) : _jsx(Login, {
      start,
      run
    })]
  });
}
createRoot(document.getElementById('root')).render(_jsx(HashRouter, {
  children: _jsx(App, {})
}));
