-- Style data-source lines. A paragraph that starts with "Source:" is wrapped in
-- a div with class "source", which custom.scss sets small and black. Decks keep
-- writing the line as plain text: Source: Ken French, through ...
function Para(el)
  local first = el.content[1]
  if first and first.t == "Str" and first.text == "Source:" then
    return pandoc.Div({el}, pandoc.Attr("", {"source"}))
  end
end
