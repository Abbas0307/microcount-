with open('src/components/AiLab.jsx', 'r', encoding='utf-8') as f:
    text = f.read().replace('\r\n', '\n')

# 1. Page wrapper background: transparent so ambient mesh gradient shines through
old_wrapper = """      id="ai-lab-section"
      style={{
        minHeight: '100vh',
        backgroundColor: '#F5F6F2',"""

new_wrapper = """      id="ai-lab-section"
      style={{
        minHeight: '100vh',
        background: 'transparent',"""

assert old_wrapper in text, "old_wrapper not found"
text = text.replace(old_wrapper, new_wrapper)

# 2. Area 1: Application Header -> Liquid Glass Floating Card
old_header = """        {/* ─── AREA 1: COMPACT APPLICATION HEADER ─── */}
        <header
          style={{
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'space-between',
            flexWrap: 'wrap',
            gap: '16px',
            paddingBottom: '16px',
            marginBottom: '16px',
            borderBottom: '1px solid #E5E9E4',
          }}
        >"""

new_header = """        {/* ─── AREA 1: COMPACT APPLICATION HEADER (Liquid Glass) ─── */}
        <header
          style={{
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'space-between',
            flexWrap: 'wrap',
            gap: '16px',
            padding: '12px 20px',
            marginBottom: '16px',
            background: 'linear-gradient(135deg, rgba(255, 255, 255, 0.86) 0%, rgba(255, 255, 255, 0.68) 100%)',
            backdropFilter: 'blur(18px) saturate(160%)',
            WebkitBackdropFilter: 'blur(18px) saturate(160%)',
            border: '1px solid rgba(255, 255, 255, 0.85)',
            boxShadow: '0 8px 32px 0 rgba(10, 30, 15, 0.05), inset 0 1px 1px 0 rgba(255, 255, 255, 0.95)',
            borderRadius: '14px',
          }}
        >"""

assert old_header in text, "old_header not found"
text = text.replace(old_header, new_header)

# 3. Header buttons: Audit Report & Model Governance -> Glass buttons
old_btn_report = """            <button
              onClick={() => setShowReportModal(true)}
              style={{
                background: '#FFFFFF',
                border: '1px solid #E5E9E4',
                borderRadius: '8px',
                padding: '6px 14px',
                fontSize: '12px',
                fontWeight: 600,
                color: '#18211F',
                cursor: 'pointer',
                display: 'flex',
                alignItems: 'center',
                gap: '6px',
              }}
            >"""

new_btn_report = """            <button
              onClick={() => setShowReportModal(true)}
              style={{
                background: 'linear-gradient(135deg, rgba(255, 255, 255, 0.82) 0%, rgba(255, 255, 255, 0.60) 100%)',
                backdropFilter: 'blur(12px)',
                WebkitBackdropFilter: 'blur(12px)',
                border: '1px solid rgba(255, 255, 255, 0.85)',
                borderRadius: '8px',
                padding: '6px 14px',
                fontSize: '12px',
                fontWeight: 600,
                color: '#0F1914',
                cursor: 'pointer',
                display: 'flex',
                alignItems: 'center',
                gap: '6px',
                boxShadow: '0 2px 8px rgba(10, 30, 15, 0.03), inset 0 1px 1px rgba(255, 255, 255, 0.9)',
                transition: 'all 0.2s ease',
              }}
            >"""

assert old_btn_report in text, "old_btn_report not found"
text = text.replace(old_btn_report, new_btn_report)

old_btn_gov = """            <button
              onClick={() => setShowValidationDashboard(true)}
              style={{
                background: '#FFFFFF',
                border: '1px solid #E5E9E4',
                borderRadius: '8px',
                padding: '6px 14px',
                fontSize: '12px',
                fontWeight: 600,
                color: '#18211F',
                cursor: 'pointer',
                display: 'flex',
                alignItems: 'center',
                gap: '6px',
              }}
            >"""

new_btn_gov = """            <button
              onClick={() => setShowValidationDashboard(true)}
              style={{
                background: 'linear-gradient(135deg, rgba(255, 255, 255, 0.82) 0%, rgba(255, 255, 255, 0.60) 100%)',
                backdropFilter: 'blur(12px)',
                WebkitBackdropFilter: 'blur(12px)',
                border: '1px solid rgba(255, 255, 255, 0.85)',
                borderRadius: '8px',
                padding: '6px 14px',
                fontSize: '12px',
                fontWeight: 600,
                color: '#0F1914',
                cursor: 'pointer',
                display: 'flex',
                alignItems: 'center',
                gap: '6px',
                boxShadow: '0 2px 8px rgba(10, 30, 15, 0.03), inset 0 1px 1px rgba(255, 255, 255, 0.9)',
                transition: 'all 0.2s ease',
              }}
            >"""

assert old_btn_gov in text, "old_btn_gov not found"
text = text.replace(old_btn_gov, new_btn_gov)

# 4. Section A: Analysis Setup Controls -> Refined Liquid Glass
old_sec_a = """        {/* SECTION A: Analysis Setup Controls (Liquid Glass) */}
        <section
          style={{
            background: 'rgba(255, 255, 255, 0.82)',
            backdropFilter: 'blur(16px)',
            WebkitBackdropFilter: 'blur(16px)',
            border: '1px solid rgba(255, 255, 255, 0.75)',
            borderRadius: '12px',
            padding: '14px 20px',
            marginBottom: '16px',
            boxShadow: '0 8px 32px rgba(10, 30, 15, 0.04), 0 1px 2px rgba(32, 243, 41, 0.06)',
          }}
        >"""

new_sec_a = """        {/* SECTION A: Analysis Setup Controls (Liquid Glass) */}
        <section
          style={{
            background: 'linear-gradient(135deg, rgba(255, 255, 255, 0.86) 0%, rgba(255, 255, 255, 0.68) 100%)',
            backdropFilter: 'blur(18px) saturate(160%)',
            WebkitBackdropFilter: 'blur(18px) saturate(160%)',
            border: '1px solid rgba(255, 255, 255, 0.85)',
            borderRadius: '14px',
            padding: '14px 20px',
            marginBottom: '16px',
            boxShadow: '0 8px 32px 0 rgba(10, 30, 15, 0.05), inset 0 1px 1px 0 rgba(255, 255, 255, 0.95), inset 0 0 0 1px rgba(255, 255, 255, 0.2)',
          }}
        >"""

assert old_sec_a in text, "old_sec_a not found"
text = text.replace(old_sec_a, new_sec_a)

# 5. Section A Specimen Select & Upload button
old_spec_select = """                  style={{
                    backgroundColor: '#F5F6F2',
                    border: '1px solid #E5E9E4',
                    borderRadius: '8px',
                    padding: '7px 12px',
                    fontSize: '12px',
                    fontWeight: 600,
                    color: '#18211F',
                    outline: 'none',
                    cursor: 'pointer',
                  }}"""

new_spec_select = """                  style={{
                    background: 'linear-gradient(135deg, rgba(255, 255, 255, 0.82) 0%, rgba(240, 246, 240, 0.65) 100%)',
                    backdropFilter: 'blur(12px)',
                    WebkitBackdropFilter: 'blur(12px)',
                    border: '1px solid rgba(255, 255, 255, 0.85)',
                    borderRadius: '8px',
                    padding: '7px 12px',
                    fontSize: '12px',
                    fontWeight: 600,
                    color: '#0F1914',
                    outline: 'none',
                    cursor: 'pointer',
                    boxShadow: 'inset 0 1px 2px rgba(10, 30, 15, 0.03), 0 1px 3px rgba(255, 255, 255, 0.8)',
                  }}"""

assert old_spec_select in text, "old_spec_select not found"
text = text.replace(old_spec_select, new_spec_select)

old_upload_btn = """              <button
                onClick={() => fileInputRef.current?.click()}
                style={{
                  background: '#FFFFFF',
                  border: '1px solid #E5E9E4',
                  borderRadius: '8px',
                  padding: '7px 14px',
                  fontSize: '12px',
                  fontWeight: 600,
                  color: '#18211F',
                  cursor: 'pointer',
                  display: 'flex',
                  alignItems: 'center',
                  gap: '6px',
                }}
              >"""

new_upload_btn = """              <button
                onClick={() => fileInputRef.current?.click()}
                style={{
                  background: 'linear-gradient(135deg, rgba(255, 255, 255, 0.82) 0%, rgba(255, 255, 255, 0.60) 100%)',
                  backdropFilter: 'blur(12px)',
                  WebkitBackdropFilter: 'blur(12px)',
                  border: '1px solid rgba(255, 255, 255, 0.85)',
                  borderRadius: '8px',
                  padding: '7px 14px',
                  fontSize: '12px',
                  fontWeight: 600,
                  color: '#0F1914',
                  cursor: 'pointer',
                  display: 'flex',
                  alignItems: 'center',
                  gap: '6px',
                  boxShadow: '0 2px 8px rgba(10, 30, 15, 0.03), inset 0 1px 1px rgba(255, 255, 255, 0.9)',
                  transition: 'all 0.2s ease',
                }}
              >"""

assert old_upload_btn in text, "old_upload_btn not found"
text = text.replace(old_upload_btn, new_upload_btn)

# 6. Viewport wrapper & Floating Toolbar
old_viewport_wrap = """          {/* ─── LEFT: MICROSCOPY VIEWPORT (~70%) ─── */}
          <div
            style={{
              background: '#FFFFFF',
              border: '1px solid #E5E9E4',
              borderRadius: '12px',
              overflow: 'hidden',
              display: 'flex',
              flexDirection: 'column',
              boxShadow: '0 1px 3px rgba(25, 45, 35, 0.02)',
              position: 'relative',
              minHeight: '560px',
            }}
          >"""

new_viewport_wrap = """          {/* ─── LEFT: MICROSCOPY VIEWPORT (~70%) (Liquid Glass Container) ─── */}
          <div
            style={{
              background: 'linear-gradient(135deg, rgba(255, 255, 255, 0.86) 0%, rgba(255, 255, 255, 0.68) 100%)',
              backdropFilter: 'blur(18px) saturate(160%)',
              WebkitBackdropFilter: 'blur(18px) saturate(160%)',
              border: '1px solid rgba(255, 255, 255, 0.85)',
              borderRadius: '14px',
              overflow: 'hidden',
              display: 'flex',
              flexDirection: 'column',
              boxShadow: '0 8px 32px 0 rgba(10, 30, 15, 0.05), inset 0 1px 1px 0 rgba(255, 255, 255, 0.95)',
              position: 'relative',
              minHeight: '560px',
            }}
          >"""

assert old_viewport_wrap in text, "old_viewport_wrap not found"
text = text.replace(old_viewport_wrap, new_viewport_wrap)

# Floating toolbar
old_floating_tb = """            {/* Minimal Floating Glass Control Bar */}
            <div
              style={{
                position: 'absolute',
                top: '14px',
                left: '50%',
                transform: 'translateX(-50%)',
                zIndex: 20,
                background: 'rgba(255, 255, 255, 0.90)',
                backdropFilter: 'blur(10px)',
                WebkitBackdropFilter: 'blur(10px)',
                border: '1px solid #E5E9E4',
                borderRadius: '30px',
                padding: '4px 14px',
                display: 'flex',
                alignItems: 'center',
                gap: '10px',
                boxShadow: '0 2px 8px rgba(25, 45, 35, 0.08)',
              }}
            >"""

new_floating_tb = """            {/* Minimal Floating Liquid Glass Control Bar */}
            <div
              style={{
                position: 'absolute',
                top: '14px',
                left: '50%',
                transform: 'translateX(-50%)',
                zIndex: 20,
                background: 'linear-gradient(135deg, rgba(255, 255, 255, 0.92) 0%, rgba(255, 255, 255, 0.76) 100%)',
                backdropFilter: 'blur(20px) saturate(180%)',
                WebkitBackdropFilter: 'blur(20px) saturate(180%)',
                border: '1px solid rgba(255, 255, 255, 0.95)',
                borderRadius: '40px',
                padding: '5px 16px',
                display: 'flex',
                alignItems: 'center',
                gap: '12px',
                boxShadow: '0 12px 36px 0 rgba(10, 30, 15, 0.10), inset 0 1px 2px 0 rgba(255, 255, 255, 1), 0 0 10px rgba(32, 243, 41, 0.15)',
              }}
            >"""

assert old_floating_tb in text, "old_floating_tb not found"
text = text.replace(old_floating_tb, new_floating_tb)

# Replace the remaining #167D63 in AiLab.jsx
text = text.replace("caliperActive ? '#167D63' : 'transparent'", "caliperActive ? '#20F329' : 'transparent'")
text = text.replace("caliperActive ? '#FFFFFF' : '#18211F'", "caliperActive ? '#07170A' : '#18211F'")
text = text.replace("viewMode === 'ai' ? '#167D63' : '#6A7871'", "viewMode === 'ai' ? '#0F7414' : '#5E6B65'")

# 7. Sidebar Inspector Panel -> Liquid Glass
old_sidebar_aside = """          {/* ─── RIGHT: CONTEXTUAL ANALYSIS INSPECTOR (~30%) ─── */}
          <aside
            style={{
              background: '#FFFFFF',
              border: '1px solid #E5E9E4',
              borderRadius: '12px',
              padding: '16px',
              boxShadow: '0 1px 3px rgba(25, 45, 35, 0.02)',
              display: 'flex',
              flexDirection: 'column',
              gap: '12px',
              overflowY: 'auto',
              maxHeight: '680px',
            }}
          >"""

new_sidebar_aside = """          {/* ─── RIGHT: CONTEXTUAL ANALYSIS INSPECTOR (~30%) (Liquid Glass) ─── */}
          <aside
            style={{
              background: 'linear-gradient(135deg, rgba(255, 255, 255, 0.86) 0%, rgba(255, 255, 255, 0.68) 100%)',
              backdropFilter: 'blur(18px) saturate(160%)',
              WebkitBackdropFilter: 'blur(18px) saturate(160%)',
              border: '1px solid rgba(255, 255, 255, 0.85)',
              borderRadius: '14px',
              padding: '16px',
              boxShadow: '0 8px 32px 0 rgba(10, 30, 15, 0.05), inset 0 1px 1px 0 rgba(255, 255, 255, 0.95)',
              display: 'flex',
              flexDirection: 'column',
              gap: '12px',
              overflowY: 'auto',
              maxHeight: '680px',
            }}
          >"""

assert old_sidebar_aside in text, "old_sidebar_aside not found"
text = text.replace(old_sidebar_aside, new_sidebar_aside)

# 8. 4 KPI Metric Cards in Area 4
old_kpi_card_1 = """                {/* 1. Candidate Detections */}
                <div style={{ background: '#F5F6F2', border: '1px solid #E5E9E4', borderRadius: '10px', padding: '12px 16px' }}>"""

new_kpi_card_1 = """                {/* 1. Candidate Detections (Liquid Glass Well) */}
                <div style={{ background: 'linear-gradient(135deg, rgba(255, 255, 255, 0.65) 0%, rgba(240, 246, 240, 0.50) 100%)', backdropFilter: 'blur(12px)', border: '1px solid rgba(255, 255, 255, 0.80)', borderRadius: '12px', padding: '14px 18px', boxShadow: 'inset 0 1px 1px rgba(255, 255, 255, 0.9), 0 2px 8px rgba(10, 30, 15, 0.02)' }}>"""

old_kpi_card_2 = """                {/* 2. Confirmed by Human Review */}
                <div style={{ background: '#F5F6F2', border: '1px solid #E5E9E4', borderRadius: '10px', padding: '12px 16px' }}>"""

new_kpi_card_2 = """                {/* 2. Confirmed by Human Review (Liquid Glass Well) */}
                <div style={{ background: 'linear-gradient(135deg, rgba(255, 255, 255, 0.65) 0%, rgba(240, 246, 240, 0.50) 100%)', backdropFilter: 'blur(12px)', border: '1px solid rgba(255, 255, 255, 0.80)', borderRadius: '12px', padding: '14px 18px', boxShadow: 'inset 0 1px 1px rgba(255, 255, 255, 0.9), 0 2px 8px rgba(10, 30, 15, 0.02)' }}>"""

old_kpi_card_3 = """                {/* 3. Review Required */}
                <div style={{ background: '#F5F6F2', border: '1px solid #E5E9E4', borderRadius: '10px', padding: '12px 16px' }}>"""

new_kpi_card_3 = """                {/* 3. Review Required (Liquid Glass Well) */}
                <div style={{ background: 'linear-gradient(135deg, rgba(255, 255, 255, 0.65) 0%, rgba(240, 246, 240, 0.50) 100%)', backdropFilter: 'blur(12px)', border: '1px solid rgba(255, 255, 255, 0.80)', borderRadius: '12px', padding: '14px 18px', boxShadow: 'inset 0 1px 1px rgba(255, 255, 255, 0.9), 0 2px 8px rgba(10, 30, 15, 0.02)' }}>"""

old_kpi_card_4 = """                {/* 4. Mean Particle Size */}
                <div style={{ background: '#F5F6F2', border: '1px solid #E5E9E4', borderRadius: '10px', padding: '12px 16px' }}>"""

new_kpi_card_4 = """                {/* 4. Mean Particle Size (Liquid Glass Well) */}
                <div style={{ background: 'linear-gradient(135deg, rgba(255, 255, 255, 0.65) 0%, rgba(240, 246, 240, 0.50) 100%)', backdropFilter: 'blur(12px)', border: '1px solid rgba(255, 255, 255, 0.80)', borderRadius: '12px', padding: '14px 18px', boxShadow: 'inset 0 1px 1px rgba(255, 255, 255, 0.9), 0 2px 8px rgba(10, 30, 15, 0.02)' }}>"""

text = text.replace(old_kpi_card_1, new_kpi_card_1)
text = text.replace(old_kpi_card_2, new_kpi_card_2)
text = text.replace(old_kpi_card_3, new_kpi_card_3)
text = text.replace(old_kpi_card_4, new_kpi_card_4)

# 9. Particle List table and Morphology breakdown containers
old_breakdown_wrap = """            <div
              style={{
                background: '#FFFFFF',
                border: '1px solid #E5E9E4',
                borderRadius: '12px',
                padding: '16px',
                boxShadow: '0 1px 3px rgba(25, 45, 35, 0.02)',
              }}
            >"""

new_breakdown_wrap = """            <div
              style={{
                background: 'linear-gradient(135deg, rgba(255, 255, 255, 0.86) 0%, rgba(255, 255, 255, 0.68) 100%)',
                backdropFilter: 'blur(18px) saturate(160%)',
                WebkitBackdropFilter: 'blur(18px) saturate(160%)',
                border: '1px solid rgba(255, 255, 255, 0.85)',
                borderRadius: '14px',
                padding: '16px',
                boxShadow: '0 8px 32px 0 rgba(10, 30, 15, 0.05), inset 0 1px 1px 0 rgba(255, 255, 255, 0.95)',
              }}
            >"""

text = text.replace(old_breakdown_wrap, new_breakdown_wrap)

# 10. Modals: Audit Report Modal, Validation Dashboard Modal, Crop Modal
old_modal_card = """          <div
            style={{
              background: '#FFFFFF',
              borderRadius: '16px',
              width: '90%',
              maxWidth: '850px',
              maxHeight: '85vh',
              overflow: 'hidden',
              display: 'flex',
              flexDirection: 'column',
              boxShadow: '0 20px 40px rgba(25, 45, 35, 0.15)',
            }}
          >"""

new_modal_card = """          <div
            style={{
              background: 'linear-gradient(135deg, rgba(255, 255, 255, 0.94) 0%, rgba(248, 252, 249, 0.88) 100%)',
              backdropFilter: 'blur(24px) saturate(180%)',
              WebkitBackdropFilter: 'blur(24px) saturate(180%)',
              border: '1px solid rgba(255, 255, 255, 0.95)',
              borderRadius: '16px',
              width: '90%',
              maxWidth: '850px',
              maxHeight: '85vh',
              overflow: 'hidden',
              display: 'flex',
              flexDirection: 'column',
              boxShadow: '0 24px 64px rgba(10, 30, 15, 0.16), inset 0 1px 2px rgba(255, 255, 255, 1)',
            }}
          >"""

text = text.replace(old_modal_card, new_modal_card)

with open('src/components/AiLab.jsx', 'w', encoding='utf-8') as f:
    f.write(text)

print("Successfully injected genuine Liquid Glass surfaces into AiLab.jsx!")
