-- Inline local SVG images in HTML output, so the text in figures is
-- selectable. EPUB and PDF keep the image references.

if not FORMAT:match('^html') then
  return {}
end

local count = 0

local function attr_escape(s)
  return (s:gsub('[&<>"]', {
    ['&'] = '&amp;', ['<'] = '&lt;', ['>'] = '&gt;', ['"'] = '&quot;',
  }))
end

-- Prefix each id of one SVG, and each reference to it, so that several
-- inlined SVGs on one page cannot share an id.
local function scope_ids(svg, prefix)
  local ids = {}
  for id in svg:gmatch('%sid="([^"]+)"') do
    ids[id] = true
  end
  svg = svg:gsub('(%sid=")([^"]+)"', function(head, id)
    return head .. prefix .. id .. '"'
  end)
  svg = svg:gsub('url%(#([^)]+)%)', function(id)
    return ids[id] and ('url(#' .. prefix .. id .. ')') or nil
  end)
  svg = svg:gsub('href="#([^"]+)"', function(id)
    return ids[id] and ('href="#' .. prefix .. id .. '"') or nil
  end)
  return svg
end

function Image(img)
  local src = img.src
  if not src:lower():match('%.svg$') or src:match('^%a[%w+.-]*:') then
    return nil
  end
  local ok, _, contents = pcall(pandoc.mediabag.fetch, src)
  local svg = ok and contents and contents:match('<svg[%s>].*')
  if not svg then
    pandoc.log.warn('inline-svg: cannot inline ' .. src)
    return nil
  end
  count = count + 1
  svg = scope_ids(svg, 'svgfig' .. count .. '-')
  local alt = pandoc.utils.stringify(img.caption)
  local label = alt ~= '' and (' aria-label="' .. attr_escape(alt) .. '"') or ''
  svg = '<svg role="img"' .. label .. svg:sub(5)
  return pandoc.RawInline('html', svg)
end
