with open('src/components/AiLab.jsx', 'r', encoding='utf-8') as f:
    text = f.read()

# 1. Update mapping in activeDataset.cells
old_cell_map = '''            circularity: p.pixels?.circularity || 0,
            confidence: p.confidence,
            conf: Math.round((p.confidence || 0.9) * 100),
            status: p.confidence > 0.85 ? 'SUSPECTED MP (HIGH CONFIDENCE)' : 'CANDIDATE PARTICLE',
            mass_ug: isCal ? (p.physical?.estimated_mass_ug ?? 0) : null,
            size_bracket: isCal ? (p.physical?.size_bracket_label || '1 - 100 µm') : 'Uncalibrated (px)',
            reviewed: p.reviewed || false,
          };'''

new_cell_map = '''            circularity: p.pixels?.circularity || 0,
            confidence: p.confidence,
            conf: Math.round((p.confidence || 0.9) * 100),
            status: p.confidence > 0.85 ? 'SUSPECTED MP (HIGH CONFIDENCE)' : 'CANDIDATE PARTICLE',
            mass_ug: isCal ? (p.physical?.estimated_mass_ug ?? 0) : null,
            size_bracket: isCal ? (p.physical?.size_bracket_label || '1 - 100 µm') : 'Uncalibrated (px)',
            reviewed: p.reviewed || false,
            class_scores: p.class_scores || null,
            top_class: p.top_class || p.class_name,
            top_score: p.top_score || p.confidence,
            second_class: p.second_class || 'None',
            second_score: p.second_score || 0.0,
            score_margin: p.score_margin || 0.0,
            classification_status: p.classification_status || 'AI_PREDICTED',
            classification_label: p.classification_label || p.class_name,
            human_status: p.human_status || (p.reviewed ? (p.is_confirmed ? 'CONFIRMED' : 'REJECTED') : 'UNREVIEWED'),
            is_confirmed: p.is_confirmed || false,
            morphology_review_status: p.morphology_review_status || 'READY FOR OPERATOR REVIEW',
            uncertainty_tier: p.uncertainty_tier || 'UNREVIEWED',
            review_recommendation: p.review_recommendation || null,
          };'''

text_norm = text.replace('\r\n', '\n')
old_map_norm = old_cell_map.replace('\r\n', '\n')
new_map_norm = new_cell_map.replace('\r\n', '\n')

assert old_map_norm in text_norm, "old_cell_map not found in AiLab.jsx"
text_norm = text_norm.replace(old_map_norm, new_map_norm, 1)

# 2. Add score bars and unambiguous warning in Inspector Particle Card
old_particle_header = '''                      {/* Particle Review Status Banner */}
                      <div
                        style={{
                          background: selectedParticle.human_status === 'CONFIRMED'
                            ? 'rgba(22, 125, 99, 0.08)'
                            : selectedParticle.human_status === 'REJECTED'
                            ? 'rgba(201, 75, 75, 0.08)'
                            : selectedParticle.morphology_review_status === 'MORPHOLOGY REVIEW REQUIRED'
                            ? 'rgba(214, 154, 54, 0.1)'
                            : '#F5F6F2','''

new_particle_header = '''                      {/* Ambiguous Classification Alert */}
                      {selectedParticle.classification_status === 'AMBIGUOUS_UNCLASSIFIED' && (
                        <div style={{ background: '#FFFBEB', color: '#B45309', border: '1px solid #FDE68A', padding: '6px 8px', borderRadius: '6px', fontSize: '10px', fontWeight: 600 }}>
                          ⚠ UNCLASSIFIED — HUMAN REVIEW REQUIRED
                          <div style={{ fontWeight: 400, fontSize: '9px', color: '#92400E', marginTop: '2px' }}>
                            Model margin too narrow between {selectedParticle.top_class} and {selectedParticle.second_class} ({((selectedParticle.score_margin || 0) * 100).toFixed(1)}% margin).
                          </div>
                        </div>
                      )}

                      {/* AI Morphology Score Breakdown */}
                      {selectedParticle.class_scores && (
                        <div style={{ background: '#F5F6F2', border: '1px solid #E5E9E4', padding: '8px 10px', borderRadius: '8px' }}>
                          <div style={{ display: 'flex', justifyContent: 'space-between', fontSize: '10px', fontWeight: 700, color: '#18211F', marginBottom: '6px' }}>
                            <span>AI Morphology Scores</span>
                            <span style={{ color: '#78827D' }}>Margin: {((selectedParticle.score_margin || 0) * 100).toFixed(1)}%</span>
                          </div>
                          {['Fibre', 'Fragment', 'Film', 'Pellet'].map((cname) => {
                            const sc = selectedParticle.class_scores[cname] || 0;
                            const pct = Math.round(sc * 100);
                            const isTop = cname === selectedParticle.top_class;
                            return (
                              <div key={cname} style={{ display: 'flex', alignItems: 'center', gap: '6px', fontSize: '10px', marginBottom: '3px' }}>
                                <span style={{ width: '52px', fontWeight: isTop ? 700 : 500, color: isTop ? '#167D63' : '#6A7871' }}>{cname}</span>
                                <div style={{ flex: 1, height: '6px', background: '#E5E9E4', borderRadius: '3px', overflow: 'hidden' }}>
                                  <div style={{ width: `${Math.min(100, pct * 2)}%`, height: '100%', background: isTop ? '#167D63' : '#94A3B8' }} />
                                </div>
                                <span style={{ width: '32px', textAlign: 'right', fontWeight: isTop ? 700 : 500, color: isTop ? '#167D63' : '#78827D' }}>{pct}%</span>
                              </div>
                            );
                          })}
                        </div>
                      )}

                      {/* 1-Click Morphology Confirmation Buttons */}
                      <div style={{ display: 'grid', gridTemplateColumns: 'repeat(4, 1fr)', gap: '4px' }}>
                        {['Fibre', 'Fragment', 'Film', 'Pellet'].map((c) => (
                          <button
                            key={c}
                            onClick={() => handleFeedback('reclassified', selectedParticle, c)}
                            style={{
                              background: selectedParticle.class === c && selectedParticle.human_status === 'CONFIRMED' ? '#167D63' : '#FFFFFF',
                              color: selectedParticle.class === c && selectedParticle.human_status === 'CONFIRMED' ? '#FFFFFF' : '#18211F',
                              border: '1px solid #D1D5DB',
                              borderRadius: '4px',
                              padding: '4px 2px',
                              fontSize: '9px',
                              fontWeight: 600,
                              cursor: 'pointer'
                            }}
                            title={`Confirm particle as ${c}`}
                          >
                            Confirm {c}
                          </button>
                        ))}
                      </div>

                      {/* Particle Review Status Banner */}
                      <div
                        style={{
                          background: selectedParticle.human_status === 'CONFIRMED'
                            ? 'rgba(22, 125, 99, 0.08)'
                            : selectedParticle.human_status === 'REJECTED'
                            ? 'rgba(201, 75, 75, 0.08)'
                            : selectedParticle.morphology_review_status === 'MORPHOLOGY REVIEW REQUIRED'
                            ? 'rgba(214, 154, 54, 0.1)'
                            : '#F5F6F2','''

old_header_norm = old_particle_header.replace('\r\n', '\n')
new_header_norm = new_particle_header.replace('\r\n', '\n')

assert old_header_norm in text_norm, "old_particle_header not found in AiLab.jsx"
text_norm = text_norm.replace(old_header_norm, new_header_norm, 1)

# Write back
with open('src/components/AiLab.jsx', 'w', encoding='utf-8', newline='\r\n') as f:
    f.write(text_norm)

print("src/components/AiLab.jsx patched successfully!")
