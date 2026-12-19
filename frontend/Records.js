import React, { useState, useEffect } from 'react';
import { X, Plus, ChevronRight, ArrowDownToLine } from 'lucide-react';
import { title } from './metrics.js';
import { api, csv, download } from './api.js';
import { jsx as _jsx, jsxs as _jsxs, Fragment as _Fragment } from "react/jsx-runtime";
export const label = o => o ? '#' + o.id + ' · ' + (o.name || o.product || o.topic || o.category || o.message || o.reason || o.issue || o.date || o.status || o.id) : '—';
export function Badge({
  value
}) {
  const color = ['Completed', 'Delivered'].includes(value) ? 'blue' : ['Active', 'Verified', 'Approved', 'On Track', 'Available', 'Read', 'Closed'].includes(value) ? 'green' : ['Delayed', 'Rejected', 'Overdue', 'Low stock', 'Expired', 'Blocked'].includes(value) ? 'red' : 'amber';
  return _jsx("span", {
    className: 'badge ' + color,
    children: value
  });
}
export function Table({
  kind,
  rows,
  open,
  db,
  cat,
  add,
  compact
}) {
  const [page, setPage] = useState(0),
    [sort, setSort] = useState('id'),
    [asc, setAsc] = useState(false);
  const pageSize = compact ? 5 : 10;
  const last = Math.max(0, Math.ceil(rows.length / pageSize) - 1);
  const current = Math.min(page, last);
  const ordered = [...rows].sort((a, b) => String(a[sort] ?? '').localeCompare(String(b[sort] ?? ''), undefined, {
    numeric: true
  }) * (asc ? 1 : -1));
  const priority = {
    projects: ['name', 'stage', 'progress', 'expected', 'status'],
    production_records: ['date', 'work_order', 'shift', 'actual', 'yield', 'wip'],
    inventory_items: ['name', 'sku', 'available', 'location', 'signal'],
    notifications: ['message', 'resource', 'created_at', 'status'],
    milestones: ['name', 'owner', 'schedule', 'status'],
    forecasts: ['item', 'date', 'demand', 'shortage', 'accuracy'],
    certifications: ['name', 'expiry', 'days_left', 'status']
  };
  const cols = ['id', ...(priority[kind] || [...Object.keys(cat.fields).filter(k => !['status', 'project', 'description'].includes(k)).slice(0, 4), ...(cat.fields.status ? ['status'] : [])])];
  return _jsxs("section", {
    className: "panel list",
    children: [_jsxs("div", {
      className: "between",
      children: [_jsxs("h3", {
        children: [compact ? 'Recent projects' : title(kind), " ", _jsx("small", {
          children: rows.length
        })]
      }), _jsxs("div", {
        className: "actions",
        children: [kind === 'forecasts' && _jsxs("label", {
          children: ["Import CSV ", _jsx("input", {
            type: "file",
            accept: ".csv",
            onChange: e => {
              const file = e.target.files[0];
              if (file) add(file);
              e.target.value = '';
            }
          })]
        }), !compact && !!rows.length && _jsxs("button", {
          onClick: () => csv(ordered, kind),
          children: [_jsx(ArrowDownToLine, {}), " CSV"]
        }), !compact && cat.rights.includes('create') && _jsxs("button", {
          className: "primary",
          onClick: () => add(),
          children: [_jsx(Plus, {}), "New record"]
        })]
      })]
    }), !rows.length ? _jsx("p", {
      children: "No records match this view."
    }) : _jsxs(_Fragment, {
      children: [_jsx("div", {
        className: "scroll",
        children: _jsxs("table", {
          children: [_jsx("thead", {
            children: _jsxs("tr", {
              children: [cols.map(k => _jsxs("th", {
                onClick: () => {
                  setSort(k);
                  setAsc(sort === k ? !asc : true);
                },
                children: [title(k), " ", sort === k ? asc ? '↑' : '↓' : '']
              }, k)), _jsx("th", {})]
            })
          }), _jsx("tbody", {
            children: ordered.slice(current * pageSize, (current + 1) * pageSize).map(o => _jsxs("tr", {
              onClick: () => open(kind, o),
              children: [cols.map(k => {
                const type = cat.fields[k]?.type || '';
                return _jsx("td", {
                  children: ['status', 'signal'].includes(k) ? _jsx(Badge, {
                    value: o[k]
                  }) : k === 'progress' ? _jsxs(_Fragment, {
                    children: [_jsx("progress", {
                      value: o[k],
                      max: "100"
                    }), " ", o[k], "%"]
                  }) : type.startsWith('@') && db[type.slice(1)] ? label(db[type.slice(1)].find(x => x.id === o[k])) : k === 'id' ? '#' + o.id : o[k] ?? '—'
                }, k);
              }), _jsx("td", {
                children: _jsx("button", {
                  "aria-label": "View details",
                  children: _jsx(ChevronRight, {})
                })
              })]
            }, o.id))
          })]
        })
      }), !compact && _jsxs("footer", {
        children: [_jsx("button", {
          disabled: !current,
          onClick: () => setPage(current - 1),
          children: "Previous"
        }), " Page ", current + 1, " of ", last + 1, " ", _jsx("button", {
          disabled: current >= last,
          onClick: () => setPage(current + 1),
          children: "Next"
        })]
      })]
    })]
  });
}
export function Editor({
  kind: k,
  record,
  profile,
  db,
  close,
  reload,
  run,
  open,
  project
}) {
  const meta = profile.catalog[k],
    client = profile.role === 'Customer';
  const [edit, setEdit] = useState(!record),
    [history, setHistory] = useState([]),
    [revs, setRevs] = useState([]),
    [reviews, setReviews] = useState([]);
  const [preview, setPreview] = useState(''),
    [note, setNote] = useState(''),
    [file, setFile] = useState(null);
  const [busy, setBusy] = useState(false);
  const id = record?.id,
    path = '/' + k + '/' + id;
  const fields = {
    ...meta.fields,
    ...(k === 'users' ? {
      password: {
        type: 'password',
        required: !id
      }
    } : {})
  };
  const [form, setForm] = useState(() => Object.fromEntries(Object.entries(fields).map(([key, {
    type: t
  }]) => [key, record?.[key] ?? (key === 'project' ? project : t.includes('|') ? t.split('|')[0] : '')])));
  useEffect(() => {
    if (!id || client) return;
    run(async () => {
      setHistory((await api.get('/history' + path)).data);
      if (k === 'documents') {
        for (const [type, set] of [['document_versions', setRevs], ['document_approvals', setReviews]]) {
          set((await api.get('/' + type, {
            params: {
              project: record.project,
              limit: 500
            }
          })).data.items.filter(x => x.document === id));
        }
      }
    });
  }, [id, k]);
  useEffect(() => () => {
    if (preview) URL.revokeObjectURL(preview);
  }, [preview]);
  function commit(fn) {
    if (busy) return;
    setBusy(true);
    run(async () => {
      await fn();
      await reload();
      close();
    }).finally(() => setBusy(false));
  }
  function submit(e) {
    e.preventDefault();
    const d = Object.fromEntries(Object.entries(form).map(([key, v]) => [key, v === '' ? null : v]));
    commit(() => id ? api.put(path, d) : api.post('/' + k, d));
  }
  async function getFile(show, revision) {
    const r = await api.get(path + '/download', {
      responseType: 'blob',
      params: {
        revision
      }
    });
    const ext = {
      'application/pdf': 'pdf',
      'image/png': 'png',
      'image/jpeg': 'jpg',
      'text/plain': 'txt',
      'text/csv': 'csv'
    }[r.data.type.split(';')[0]];
    if (show && ext) setPreview(URL.createObjectURL(r.data));else download(r.data, 'document-' + id + '.' + (ext || 'bin'));
  }
  return _jsx("div", {
    className: "overlay",
    children: _jsxs("section", {
      className: "drawer",
      children: [_jsxs("div", {
        className: "between",
        children: [_jsxs("h2", {
          children: [id ? '#' + id : 'New', " \xB7 ", title(k)]
        }), _jsx("button", {
          onClick: close,
          children: _jsx(X, {})
        })]
      }), edit ? _jsxs("form", {
        onSubmit: submit,
        children: [_jsx("div", {
          className: "formgrid",
          children: Object.entries(fields).map(([key, {
            type: t,
            required
          }]) => {
            if (client && ['status', 'engineer', 'return_tracking', 'decision_note', 'tracking', 'evidence'].includes(key) || k === 'documents' && ['status', 'owner'].includes(key) || k === 'comments' && key === 'author') return null;
            const props = {
              required,
              value: form[key],
              onChange: e => setForm({
                ...form,
                [key]: e.target.value
              }),
              disabled: !!id && (key === 'project' || k === 'inventory_items' && ['stock', 'allocated'].includes(key) || k === 'projects' && ['customer', 'facility'].includes(key))
            };
            const options = t.startsWith('@') ? (db[t.slice(1)] || []).filter(o => (!o.project || !form.project || o.project === Number(form.project)) && !(k === t.slice(1) && id === o.id)).map(o => [o.id, label(o)]) : t.includes('|') ? t.split('|').map(v => [v, v]) : null;
            return _jsxs("label", {
              className: t === 'memo' ? 'full' : '',
              children: [title(key), required ? ' *' : '', options ? _jsxs("select", {
                ...props,
                children: [_jsx("option", {
                  value: "",
                  children: "Select\u2026"
                }), options.map(([v, l]) => _jsx("option", {
                  value: v,
                  children: l
                }, v))]
              }) : t === 'memo' ? _jsx("textarea", {
                ...props,
                rows: "4"
              }) : _jsx("input", {
                ...props,
                type: t === '~' ? 'date' : ['#', '$', '%'].includes(t) ? 'number' : key === 'password' ? 'password' : key === 'email' ? 'email' : 'text',
                min: "0",
                max: t === '%' ? 100 : undefined,
                step: t === '#' ? 1 : 'any'
              })]
            }, key);
          })
        }), _jsxs("footer", {
          children: [_jsx("button", {
            type: "button",
            onClick: () => id ? setEdit(false) : close(),
            children: "Cancel"
          }), _jsx("button", {
            disabled: busy,
            className: "primary",
            children: "Save record"
          })]
        })]
      }) : _jsxs(_Fragment, {
        children: [_jsxs("div", {
          className: "actions",
          children: [meta.rights.includes('edit') && _jsx("button", {
            className: "primary",
            onClick: () => setEdit(true),
            children: "Edit"
          }), meta.rights.includes('delete') && _jsx("button", {
            className: "danger",
            onClick: () => confirm('Delete this record?') && commit(() => api.delete(path)),
            children: "Delete"
          }), k === 'projects' && _jsx("button", {
            onClick: () => run(async () => download((await api.get('/bundle/' + id, {
              responseType: 'blob'
            })).data, 'approved-' + id + '.zip')),
            children: "Approved files ZIP"
          }), k === 'notifications' && _jsx("button", {
            onClick: () => run(async () => {
              await api.put(path + '/read');
              await reload();
              open(record.resource, (await api.get('/' + record.resource + '/' + record.record)).data);
            }),
            children: "Mark read and open"
          }), client && k === 'repair_cases' && record.status === 'Quoted' && record.approval === 'Pending' && ['Approved', 'Rejected'].map(approval => _jsxs("button", {
            onClick: () => commit(() => api.put('/repairs/' + id + '/quote', {
              approval
            })),
            children: [approval === 'Approved' ? 'Approve' : 'Reject', " quote"]
          }, approval))]
        }), _jsx("dl", {
          children: Object.entries(record).map(([key, value]) => {
            const type = meta.fields[key]?.type;
            const target = type?.startsWith('@') ? type.slice(1) : null;
            const related = db[target]?.find(o => o.id === value);
            return _jsxs(React.Fragment, {
              children: [_jsx("dt", {
                children: title(key)
              }), _jsx("dd", {
                children: related ? _jsx("button", {
                  onClick: () => open(target, related),
                  children: label(related)
                }) : value ?? '—'
              })]
            }, key);
          })
        }), k === 'rma_requests' && _jsxs(_Fragment, {
          children: [_jsx("h3", {
            children: "Supporting files"
          }), Array.from(record.description.matchAll(/\[Evidence: (rma-\d+-[a-f0-9]+\.\w+)\]/g), m => _jsxs("button", {
            onClick: () => run(async () => download((await api.get('/rma/' + id + '/evidence/' + m[1], {
              responseType: 'blob'
            })).data, m[1])),
            children: ["Download ", m[1].slice(-10)]
          }, m[1])), [1, 2, 11, 12].includes(profile.user.role) && _jsxs(_Fragment, {
            children: [_jsx("input", {
              type: "file",
              accept: ".png,.jpg,.jpeg,.pdf,.txt,.csv",
              onChange: e => setFile(e.target.files[0])
            }), _jsx("button", {
              disabled: busy || !file,
              onClick: () => commit(() => {
                const body = new FormData();
                body.append('file', file);
                return api.post('/rma/' + id + '/evidence', body);
              }),
              children: "Attach evidence"
            })]
          })]
        }), k === 'documents' && _jsxs(_Fragment, {
          children: [_jsxs("div", {
            className: "actions",
            children: [_jsx("button", {
              onClick: () => run(() => getFile(true)),
              children: "Preview"
            }), _jsx("button", {
              onClick: () => run(() => getFile(false)),
              children: "Download"
            }), revs.map(v => _jsxs("button", {
              onClick: () => run(() => getFile(false, v.revision)),
              children: ["v", v.revision, " \xB7 ", v.filename]
            }, v.id))]
          }), preview && _jsx("iframe", {
            title: "Preview",
            src: preview
          }), meta.rights.includes('edit') && _jsxs(_Fragment, {
            children: [_jsx("h3", {
              children: "Upload revision"
            }), _jsx("input", {
              type: "file",
              accept: ".txt,.csv,.jpg,.jpeg,.pdf,.png",
              onChange: e => setFile(e.target.files[0])
            }), _jsx("button", {
              disabled: busy || !file,
              onClick: () => commit(() => {
                const body = new FormData();
                body.append('file', file);
                return api.post(path + '/upload', body);
              }),
              children: "Upload \xB7 8 MB max"
            }), _jsx("h3", {
              children: "Approval"
            }), _jsx("input", {
              placeholder: "Review comment",
              value: note,
              onChange: e => setNote(e.target.value)
            }), _jsx("div", {
              className: "actions",
              children: (record.status === 'Submitted' ? [1, 3, 4, 7].includes(profile.user.role) ? ['Approved', 'Rejected'] : [] : record.status === 'Approved' ? [] : ['Submitted']).map(decision => _jsx("button", {
                disabled: busy || !note.trim(),
                onClick: () => commit(() => api.post(path + '/review', {
                  decision,
                  comment: note
                })),
                children: {
                  Submitted: 'Submit',
                  Approved: 'Approve',
                  Rejected: 'Reject'
                }[decision]
              }, decision))
            }), reviews.map(v => _jsxs("p", {
              children: ["v", v.revision, " \xB7 ", v.reviewer, " \xB7 ", v.decision, " \xB7 ", v.comment]
            }, v.id))]
          })]
        }), history.length > 0 && _jsxs(_Fragment, {
          children: [_jsx("h3", {
            children: "Activity history"
          }), history.map(h => _jsxs("details", {
            children: [_jsxs("summary", {
              children: [h.action, " \xB7 ", h.actor, " \xB7 ", h.created_at]
            }), _jsx("pre", {
              children: JSON.stringify(JSON.parse(h.snapshot), null, 2)
            })]
          }, h.id))]
        })]
      })]
    })
  });
}
