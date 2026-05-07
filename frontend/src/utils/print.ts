import JsBarcode from 'jsbarcode'

export const generateBarcode = (elementId: string, value: string) => {
  const element = document.getElementById(elementId)
  if (element) {
    JsBarcode(element, value, {
      format: 'CODE128',
      width: 2,
      height: 60,
      displayValue: true,
      fontSize: 14,
      margin: 10
    })
  }
}

export const printElement = (elementId: string) => {
  const element = document.getElementById(elementId)
  if (!element) return

  const printWindow = window.open('', '_blank')
  if (!printWindow) return

  printWindow.document.write(`
    <!DOCTYPE html>
    <html>
    <head>
      <title>打印</title>
      <style>
        body { font-family: 'SimSun', serif; margin: 0; padding: 20px; }
        .print-header { text-align: center; margin-bottom: 20px; border-bottom: 2px solid #000; padding-bottom: 15px; }
        .print-title { font-size: 22px; font-weight: bold; margin-bottom: 8px; }
        .print-subtitle { font-size: 14px; color: #666; }
        .info-row { display: flex; margin-bottom: 8px; font-size: 14px; }
        .info-label { width: 80px; color: #666; }
        .info-value { flex: 1; }
        table { width: 100%; border-collapse: collapse; margin: 15px 0; }
        th, td { border: 1px solid #333; padding: 8px; text-align: left; font-size: 13px; }
        th { background: #f5f5f5; font-weight: bold; }
        .total-row { font-weight: bold; background: #f9f9f9; }
        .barcode-container { text-align: center; margin: 20px 0; }
        .footer { margin-top: 30px; font-size: 12px; color: #666; }
        @media print { body { padding: 10px; } }
      </style>
    </head>
    <body>
      ${element.innerHTML}
    </body>
    </html>
  `)

  printWindow.document.close()
  printWindow.onload = () => {
    printWindow.print()
    printWindow.close()
  }
}

export const formatMoney = (value: number | string): string => {
  const num = typeof value === 'string' ? parseFloat(value) : value
  return num.toFixed(2)
}

export const formatDateTime = (value: string): string => {
  if (!value) return ''
  const date = new Date(value)
  return date.toLocaleString('zh-CN', {
    year: 'numeric',
    month: '2-digit',
    day: '2-digit',
    hour: '2-digit',
    minute: '2-digit'
  })
}
